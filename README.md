# Zero-Touch Deployments

A local e-commerce application for the Capstone 3 project. The app includes a Flask API with PostgreSQL persistence and a React storefront for browsing products, managing a cart, checking out, and viewing order history. The admin user is seeded via environment variables.

## Local quick start

1. Duplicate the sample environment file:
   - `copy .env.example .env` on Windows
2. Start the stack:
   - `docker compose up --build`
3. Open the app:
   - `http://localhost:5173`
4. API endpoint:
   - `http://localhost:5000`

## Admin login

Set these variables before running the app if you want a seeded admin account:

- `ADMIN_EMAIL=admin@zero-touch.local`
- `ADMIN_PASSWORD=admin123!`

## Manual development run

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
flask --app app run --debug
```

Frontend:

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

## Included functionality

- User registration and login
- Product catalog and admin product creation
- Cart management and checkout
- Persistent order lifecycle tracking
- Dockerized local environment with PostgreSQL

## Notes

This project intentionally does not include Terraform, AWS provisioning, or GitHub Actions deployment workflows. It stays focused on the application layer and local development experience.
