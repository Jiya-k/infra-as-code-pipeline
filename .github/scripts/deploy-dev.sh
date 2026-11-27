#!/usr/bin/env bash
set -Eeuo pipefail

REGION="${AWS_REGION:-ap-south-1}"
CLUSTER="${ECS_CLUSTER:-zero-touch-dev-cluster}"
BACKEND_SERVICE="${BACKEND_SERVICE:-zero-touch-dev-backend}"
FRONTEND_SERVICE="${FRONTEND_SERVICE:-zero-touch-dev-frontend}"

BACKEND_TG="${BACKEND_TG:-arn:aws:elasticloadbalancing:ap-south-1:628270103512:targetgroup/zt-dev-backend/a896cb8285fba806}"
FRONTEND_TG="${FRONTEND_TG:-arn:aws:elasticloadbalancing:ap-south-1:628270103512:targetgroup/zt-dev-frontend/d134c2e536eb55b2}"

TIMEOUT_SECONDS=300

if [[ $# -ne 4 ]]; then
  echo "Usage: deploy-dev.sh PREVIOUS_BACKEND PREVIOUS_FRONTEND BACKEND_TASK_JSON FRONTEND_TASK_JSON"
  exit 1
fi

BACKEND_PREVIOUS="$1"
FRONTEND_PREVIOUS="$2"
BACKEND_JSON="$3"
FRONTEND_JSON="$4"

DEPLOYMENT_STARTED=false

# Validate required input files.
for file in "$BACKEND_JSON" "$FRONTEND_JSON"; do
  if [[ ! -f "$file" ]]; then
    echo "ERROR: Task definition file not found: $file"
    exit 1
  fi
done

# Return the number of healthy targets in a target group.
healthy_targets() {
  local target_group="$1"

  aws elbv2 describe-target-health \
    --target-group-arn "$target_group" \
    --region "$REGION" \
    --query 'length(TargetHealthDescriptions[?TargetHealth.State==`healthy`])' \
    --output text
}

# Read the primary deployment rollout state for an ECS service.
primary_rollout_state() {
  local service="$1"

  aws ecs describe-services \
    --cluster "$CLUSTER" \
    --services "$service" \
    --region "$REGION" \
    --query "services[0].deployments[?status=='PRIMARY'].rolloutState | [0]" \
    --output text
}

# Verify that a value is a non-negative integer.
is_uint() {
  [[ "$1" =~ ^[0-9]+$ ]]
}

echo "Registering new ECS task definitions..."

BACKEND_NEW=$(aws ecs register-task-definition \
  --cli-input-json "file://${BACKEND_JSON}" \
  --region "$REGION" \
  --query 'taskDefinition.taskDefinitionArn' \
  --output text)

FRONTEND_NEW=$(aws ecs register-task-definition \
  --cli-input-json "file://${FRONTEND_JSON}" \
  --region "$REGION" \
  --query 'taskDefinition.taskDefinitionArn' \
  --output text)

if [[ -z "$BACKEND_NEW" || "$BACKEND_NEW" == "None" ||
      -z "$FRONTEND_NEW" || "$FRONTEND_NEW" == "None" ]]; then
  echo "ERROR: Failed to register both task definitions."
  exit 1
fi

echo "Backend new revision: $BACKEND_NEW"
echo "Frontend new revision: $FRONTEND_NEW"

rollback() {
  local reason="${1:-Deployment validation failed}"

  echo "ROLLBACK TRIGGERED: $reason"

  # Prevent the error trap from recursively invoking rollback.
  trap - ERR
  set +e

  echo "Restoring previous backend revision..."

  aws ecs update-service \
    --cluster "$CLUSTER" \
    --service "$BACKEND_SERVICE" \
    --task-definition "$BACKEND_PREVIOUS" \
    --region "$REGION" \
    --no-cli-pager

  local backend_update_rc=$?

  echo "Restoring previous frontend revision..."

  aws ecs update-service \
    --cluster "$CLUSTER" \
    --service "$FRONTEND_SERVICE" \
    --task-definition "$FRONTEND_PREVIOUS" \
    --region "$REGION" \
    --no-cli-pager

  local frontend_update_rc=$?

  if [[ "$backend_update_rc" -ne 0 || "$frontend_update_rc" -ne 0 ]]; then
    echo "WARNING: One or more rollback update requests failed."
  fi

  echo "Waiting for previous revisions, completed rollouts and healthy ALB targets..."

  local rollback_deadline=$(( $(date +%s) + TIMEOUT_SECONDS ))

  while (( $(date +%s) < rollback_deadline )); do

    local backend_state frontend_state
    local backend_rollout frontend_rollout
    local backend_running backend_desired
    local frontend_running frontend_desired
    local backend_pending frontend_pending
    local backend_healthy frontend_healthy

    backend_state=$(aws ecs describe-services \
      --cluster "$CLUSTER" \
      --services "$BACKEND_SERVICE" \
      --region "$REGION" \
      --query 'services[0].taskDefinition' \
      --output text)

    frontend_state=$(aws ecs describe-services \
      --cluster "$CLUSTER" \
      --services "$FRONTEND_SERVICE" \
      --region "$REGION" \
      --query 'services[0].taskDefinition' \
      --output text)

    backend_rollout=$(primary_rollout_state "$BACKEND_SERVICE")
    frontend_rollout=$(primary_rollout_state "$FRONTEND_SERVICE")

    backend_running=$(aws ecs describe-services \
      --cluster "$CLUSTER" --services "$BACKEND_SERVICE" \
      --region "$REGION" \
      --query 'services[0].runningCount' --output text)

    backend_desired=$(aws ecs describe-services \
      --cluster "$CLUSTER" --services "$BACKEND_SERVICE" \
      --region "$REGION" \
      --query 'services[0].desiredCount' --output text)

    frontend_running=$(aws ecs describe-services \
      --cluster "$CLUSTER" --services "$FRONTEND_SERVICE" \
      --region "$REGION" \
      --query 'services[0].runningCount' --output text)

    frontend_desired=$(aws ecs describe-services \
      --cluster "$CLUSTER" --services "$FRONTEND_SERVICE" \
      --region "$REGION" \
      --query 'services[0].desiredCount' --output text)

    backend_pending=$(aws ecs describe-services \
      --cluster "$CLUSTER" --services "$BACKEND_SERVICE" \
      --region "$REGION" \
      --query 'services[0].pendingCount' --output text)

    frontend_pending=$(aws ecs describe-services \
      --cluster "$CLUSTER" --services "$FRONTEND_SERVICE" \
      --region "$REGION" \
      --query 'services[0].pendingCount' --output text)

    backend_healthy=$(healthy_targets "$BACKEND_TG")
    frontend_healthy=$(healthy_targets "$FRONTEND_TG")

    if is_uint "$backend_running" &&
       is_uint "$backend_desired" &&
       is_uint "$frontend_running" &&
       is_uint "$frontend_desired" &&
       is_uint "$backend_pending" &&
       is_uint "$frontend_pending" &&
       is_uint "$backend_healthy" &&
       is_uint "$frontend_healthy"; then

      if [[ "$backend_state" == "$BACKEND_PREVIOUS" &&
            "$frontend_state" == "$FRONTEND_PREVIOUS" &&
            "$backend_rollout" == "COMPLETED" &&
            "$frontend_rollout" == "COMPLETED" &&
            "$backend_running" -eq "$backend_desired" &&
            "$frontend_running" -eq "$frontend_desired" &&
            "$backend_pending" -eq 0 &&
            "$frontend_pending" -eq 0 &&
            "$backend_healthy" -ge "$backend_desired" &&
            "$frontend_healthy" -ge "$frontend_desired" ]]; then

        echo "SUCCESS: Previous revisions restored."
        echo "Both ECS rollouts completed and ALB targets are healthy."
        exit 1
      fi
    fi

    sleep 10
  done

  echo "CRITICAL: Rollback requested but full recovery was not confirmed."
  exit 1
}

on_error() {
  local exit_code=$?

  if [[ "$DEPLOYMENT_STARTED" == "true" ]]; then
    rollback "Unexpected deployment command failure (exit ${exit_code})."
  fi

  exit "$exit_code"
}

trap on_error ERR

echo "Starting coordinated ECS deployment..."

DEPLOYMENT_STARTED=true

aws ecs update-service \
  --cluster "$CLUSTER" \
  --service "$BACKEND_SERVICE" \
  --task-definition "$BACKEND_NEW" \
  --region "$REGION" \
  --no-cli-pager

aws ecs update-service \
  --cluster "$CLUSTER" \
  --service "$FRONTEND_SERVICE" \
  --task-definition "$FRONTEND_NEW" \
  --region "$REGION" \
  --no-cli-pager

echo "Monitoring both deployments for a maximum of ${TIMEOUT_SECONDS} seconds..."

deadline=$(( $(date +%s) + TIMEOUT_SECONDS ))

while (( $(date +%s) < deadline )); do

  backend_state=$(aws ecs describe-services \
    --cluster "$CLUSTER" --services "$BACKEND_SERVICE" \
    --region "$REGION" \
    --query 'services[0].taskDefinition' --output text)

  frontend_state=$(aws ecs describe-services \
    --cluster "$CLUSTER" --services "$FRONTEND_SERVICE" \
    --region "$REGION" \
    --query 'services[0].taskDefinition' --output text)

  backend_rollout=$(primary_rollout_state "$BACKEND_SERVICE")
  frontend_rollout=$(primary_rollout_state "$FRONTEND_SERVICE")

  backend_counts=$(aws ecs describe-services \
    --cluster "$CLUSTER" --services "$BACKEND_SERVICE" \
    --region "$REGION" \
    --query 'services[0].[runningCount,desiredCount,pendingCount]' \
    --output text)

  frontend_counts=$(aws ecs describe-services \
    --cluster "$CLUSTER" --services "$FRONTEND_SERVICE" \
    --region "$REGION" \
    --query 'services[0].[runningCount,desiredCount,pendingCount]' \
    --output text)

  read -r backend_running backend_desired backend_pending <<< "$backend_counts"
  read -r frontend_running frontend_desired frontend_pending <<< "$frontend_counts"

  backend_healthy=$(healthy_targets "$BACKEND_TG")
  frontend_healthy=$(healthy_targets "$FRONTEND_TG")

  echo "Backend: $backend_running/$backend_desired tasks, $backend_healthy healthy targets, rollout: $backend_rollout"
  echo "Frontend: $frontend_running/$frontend_desired tasks, $frontend_healthy healthy targets, rollout: $frontend_rollout"

  if [[ "$backend_state" != "$BACKEND_NEW" ||
        "$frontend_state" != "$FRONTEND_NEW" ]]; then
    rollback "An ECS service did not retain its expected new task definition."
  fi

  if [[ "$backend_rollout" == "FAILED" ||
        "$frontend_rollout" == "FAILED" ]]; then
    rollback "ECS reported a failed deployment rollout."
  fi

  if ! is_uint "$backend_running" ||
     ! is_uint "$backend_desired" ||
     ! is_uint "$frontend_running" ||
     ! is_uint "$frontend_desired" ||
     ! is_uint "$backend_pending" ||
     ! is_uint "$frontend_pending" ||
     ! is_uint "$backend_healthy" ||
     ! is_uint "$frontend_healthy"; then
    echo "WARNING: Received invalid numeric deployment metrics. Retrying..."
    sleep 10
    continue
  fi

  if [[ "$backend_rollout" == "COMPLETED" &&
        "$frontend_rollout" == "COMPLETED" &&
        "$backend_running" -eq "$backend_desired" &&
        "$frontend_running" -eq "$frontend_desired" &&
        "$backend_pending" -eq 0 &&
        "$frontend_pending" -eq 0 &&
        "$backend_healthy" -ge "$backend_desired" &&
        "$frontend_healthy" -ge "$frontend_desired" ]]; then

    echo "SUCCESS: Both ECS deployments completed."
    echo "Both services and ALB target groups are healthy."
    exit 0
  fi

  sleep 10
done

rollback "Five-minute deployment health deadline exceeded."