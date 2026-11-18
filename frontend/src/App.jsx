import { useEffect, useState } from 'react'
import { BrowserRouter, Routes, Route, Link, Navigate, useNavigate } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'
import api from './api/client'
import { setCredentials, logout } from './store/authSlice'
import { setCart, clearCart } from './store/cartSlice'
import ProtectedRoute from './components/ProtectedRoute'
import './App.css'

const formatMoney = (value) => new Intl.NumberFormat('en-US', {
  style: 'currency',
  currency: 'USD',
}).format(Number(value || 0))

function HomePage() {
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const dispatch = useDispatch()

  useEffect(() => {
    const loadProducts = async () => {
      try {
        const { data } = await api.get('/products')
        setProducts(data.items || [])
      } catch (err) {
        setError('Unable to load products.')
      } finally {
        setLoading(false)
      }
    }

    loadProducts()
  }, [])

  const addToCart = async (productId) => {
    try {
      await api.post('/cart/items', { product_id: productId, quantity: 1 })
      const { data } = await api.get('/cart')
      dispatch(setCart(data || { items: [], subtotal: 0, total: 0 }))
    } catch (err) {
      alert(err.response?.data?.error?.message || 'Please log in to add products to your cart.')
    }
  }

  return (
    <div className="page-shell">
      <section className="hero-banner">
        <div>
          <p className="eyebrow">Zero-Touch Commerce</p>
          <h1>Smarter buying for modern teams.</h1>
          <p>Built for quick, secure order flow with persistent inventory and clean customer journeys.</p>
        </div>
      </section>

      <section className="catalog-section">
        <div className="section-header">
          <h2>Featured products</h2>
        </div>

        {loading && <p>Loading products...</p>}
        {error && <p className="error-text">{error}</p>}

        <div className="product-grid">
          {products.map((product) => (
            <article key={product.id} className="product-card">
              <div className="product-image" style={{ backgroundImage: `url(${product.image_url || 'https://images.unsplash.com/photo-1524758631624-e2822e304c36?auto=format&fit=crop&w=900&q=80'})` }} />
              <div className="product-body">
                <h3>{product.name}</h3>
                <p>{product.description}</p>
                <div className="product-meta">
                  <span>{formatMoney(product.price)}</span>
                  <button onClick={() => addToCart(product.id)}>Add to cart</button>
                </div>
              </div>
            </article>
          ))}
        </div>
      </section>
    </div>
  )
}

function LoginPage() {
  const navigate = useNavigate()
  const dispatch = useDispatch()
  const [form, setForm] = useState({ email: '', password: '' })

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      const { data } = await api.post('/auth/login', form)
      dispatch(setCredentials({ token: data.token, user: data.user }))
      navigate('/')
    } catch (err) {
      alert(err.response?.data?.error?.message || err.response?.data?.message || 'Login failed')
    }
  }

  return (
    <div className="auth-card">
      <h2>Login</h2>
      <form onSubmit={handleSubmit} className="stacked-form">
        <input value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="Email" />
        <input type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} placeholder="Password" />
        <button type="submit">Sign in</button>
      </form>
    </div>
  )
}


function RegisterPage() {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    first_name: '',
    last_name: '',
    email: '',
    password: ''
  })

  const handleSubmit = async (e) => {
    e.preventDefault()

    try {
      const payload = {
        first_name: form.first_name.trim(),
        last_name: form.last_name.trim(),
        email: form.email.trim(),
        password: form.password
      }

      await api.post('/auth/register', payload)
      alert('Account created successfully. Please log in.')
      navigate('/login')
    } catch (err) {
      const details = err.response?.data?.error?.details

      if (details) {
        const messages = Object.entries(details)
          .map(([field, errors]) => `${field}: ${errors.join(', ')}`)
          .join('\n')

        alert(messages)
      } else {
        alert(
          err.response?.data?.error?.message ||
          err.response?.data?.message ||
          'Registration failed'
        )
      }
    }
  }

  return (
    <div className="auth-card">
      <h2>Create account</h2>

      <form onSubmit={handleSubmit} className="stacked-form">
        <input
          value={form.first_name}
          onChange={(e) =>
            setForm({ ...form, first_name: e.target.value })
          }
          placeholder="First name"
          required
        />

        <input
          value={form.last_name}
          onChange={(e) =>
            setForm({ ...form, last_name: e.target.value })
          }
          placeholder="Last name"
          required
        />

        <input
          type="email"
          value={form.email}
          onChange={(e) =>
            setForm({ ...form, email: e.target.value })
          }
          placeholder="Email"
          required
        />

        <input
          type="password"
          value={form.password}
          onChange={(e) =>
            setForm({ ...form, password: e.target.value })
          }
          placeholder="Password (minimum 8 characters)"
          minLength={8}
          required
        />

        <button type="submit">Register</button>
      </form>
    </div>
  )
}


function CartPage() {
  const dispatch = useDispatch()
  const { items, subtotal, total } = useSelector((state) => state.cart)

  useEffect(() => {
    const loadCart = async () => {
      try {
        const { data } = await api.get('/cart')
        dispatch(setCart(data || { items: [], subtotal: 0, total: 0 }))
      } catch (err) {
        console.error(err)
      }
    }

    loadCart()
  }, [dispatch])

  const updateQuantity = async (itemId, quantity) => {
    try {
      if (quantity <= 0) {
        await api.delete(`/cart/items/${itemId}`)
      } else {
        await api.put(`/cart/items/${itemId}`, { quantity })
      }
      const { data } = await api.get('/cart')
      dispatch(setCart(data || { items: [], subtotal: 0, total: 0 }))
    } catch (err) {
      alert(err.response?.data?.error?.message || 'Unable to update cart.')
    }
  }

  return (
    <div className="page-shell">
      <h2>Shopping cart</h2>
      {items.length === 0 ? <p>Your cart is empty.</p> : items.map((item) => (
        <div key={item.id} className="cart-item">
          <span>{item.product_name || 'Product'} x {item.quantity}</span>
          <input type="number" min="0" value={item.quantity} onChange={(e) => updateQuantity(item.id, Number(e.target.value))} />
        </div>
      ))}
      <p>Subtotal: {formatMoney(subtotal)}</p>
      <p>Total: {formatMoney(total)}</p>
      <Link to="/checkout" className="primary-link">Proceed to checkout</Link>
    </div>
  )
}

function CheckoutPage() {
  const navigate = useNavigate()
  const dispatch = useDispatch()
  const { items } = useSelector((state) => state.cart)
  const [shippingAddress, setShippingAddress] = useState('')
  const [shippingName, setShippingName] = useState('')
  const [shippingCity, setShippingCity] = useState('')
  const [shippingPostalCode, setShippingPostalCode] = useState('')
  const [shippingCountry, setShippingCountry] = useState('')

  const placeOrder = async () => {
    try {
      await api.post('/checkout', {
        shipping_name: shippingName,
        shipping_address: shippingAddress,
        shipping_city: shippingCity,
        shipping_postal_code: shippingPostalCode,
        shipping_country: shippingCountry,
      })
      dispatch(clearCart())
      navigate('/orders')
    } catch (err) {
      alert(err.response?.data?.error?.message || err.response?.data?.message || 'Checkout failed')
    }
  }

  return (
    <div className="page-shell">
      <h2>Checkout</h2>
      {items.length === 0 ? <p>Your cart is empty.</p> : (
        <div className="stacked-form checkout-form">
          <input value={shippingName} onChange={(e) => setShippingName(e.target.value)} placeholder="Full name" />
          <textarea value={shippingAddress} onChange={(e) => setShippingAddress(e.target.value)} placeholder="Shipping address" />
          <input value={shippingCity} onChange={(e) => setShippingCity(e.target.value)} placeholder="City" />
          <input value={shippingPostalCode} onChange={(e) => setShippingPostalCode(e.target.value)} placeholder="Postal code" />
          <input value={shippingCountry} onChange={(e) => setShippingCountry(e.target.value)} placeholder="Country" />
          <button onClick={placeOrder}>Place order</button>
        </div>
      )}
    </div>
  )
}

function OrdersPage() {
  const [orders, setOrders] = useState([])

  useEffect(() => {
    const loadOrders = async () => {
      const { data } = await api.get('/orders')
      setOrders(data.orders || [])
    }

    loadOrders()
  }, [])

  return (
    <div className="page-shell">
      <h2>Your orders</h2>
      {orders.length === 0 ? <p>No orders yet.</p> : orders.map((order) => (
        <div key={order.id} className="order-card">
          <p>Order #{order.id}</p>
          <p>Status: {order.status}</p>
          <p>Total: {formatMoney(order.total_amount)}</p>
        </div>
      ))}
    </div>
  )
}

function AdminPage() {
  const [products, setProducts] = useState([])
  const [form, setForm] = useState({ name: '', description: '', price: '', slug: '' })

  useEffect(() => {
    const loadProducts = async () => {
      const { data } = await api.get('/products')
      setProducts(data.items || [])
    }

    loadProducts()
  }, [])

  const submitProduct = async (e) => {
    e.preventDefault()
    await api.post('/admin/products', { ...form, price: Number(form.price) })
    const { data } = await api.get('/products')
    setProducts(data.items || [])
    setForm({ name: '', description: '', price: '', slug: '' })
  }

  return (
    <div className="page-shell">
      <h2>Admin dashboard</h2>
      <form onSubmit={submitProduct} className="stacked-form admin-form">
        <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Product name" />
        <input value={form.slug} onChange={(e) => setForm({ ...form, slug: e.target.value })} placeholder="Slug" />
        <textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="Description" />
        <input type="number" step="0.01" value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} placeholder="Price" />
        <button type="submit">Add product</button>
      </form>
      <ul className="admin-list">
        {products.map((product) => <li key={product.id}>{product.name} - {formatMoney(product.price)}</li>)}
      </ul>
    </div>
  )
}

function AppLayout() {
  const { user, token } = useSelector((state) => state.auth)
  const dispatch = useDispatch()
  const navigate = useNavigate()

  const handleLogout = () => {
    dispatch(logout())
    dispatch(clearCart())
    navigate('/login')
  }

  return (
    <>
      <header className="topbar">
        <nav className="nav">
          <Link to="/">Home</Link>
          <Link to="/cart">Cart</Link>
          <Link to="/orders">Orders</Link>
          {user?.role === 'admin' && <Link to="/admin">Admin</Link>}
          {!token ? (
            <>
              <Link to="/login">Login</Link>
              <Link to="/register">Register</Link>
            </>
          ) : (
            <button onClick={handleLogout} className="logout-button">Logout</button>
          )}
        </nav>
      </header>

      <main className="content-wrap">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/cart" element={<ProtectedRoute><CartPage /></ProtectedRoute>} />
          <Route path="/checkout" element={<ProtectedRoute><CheckoutPage /></ProtectedRoute>} />
          <Route path="/orders" element={<ProtectedRoute><OrdersPage /></ProtectedRoute>} />
          <Route path="/admin" element={<ProtectedRoute adminOnly><AdminPage /></ProtectedRoute>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AppLayout />
    </BrowserRouter>
  )
}
