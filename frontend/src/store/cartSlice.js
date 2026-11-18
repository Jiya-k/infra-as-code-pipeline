import { createSlice } from '@reduxjs/toolkit'

const initialState = {
  items: [],
  subtotal: 0,
  total: 0,
}

const cartSlice = createSlice({
  name: 'cart',
  initialState,
  reducers: {
    setCart: (state, action) => {
      state.items = action.payload.items || []
      state.subtotal = Number(action.payload.subtotal || 0)
      state.total = Number(action.payload.total || 0)
    },
    clearCart: (state) => {
      state.items = []
      state.subtotal = 0
      state.total = 0
    },
  },
})

export const { setCart, clearCart } = cartSlice.actions
export default cartSlice.reducer
