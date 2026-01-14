import { useEffect, useState } from 'react';
import api from './api';
import 'bootstrap/dist/js/bootstrap.bundle.min.js';

function App() {
  const [games, setGames] = useState([]);
  const [cart, setCart] = useState([]);

  const [loading, setLoading] = useState(true);
  const [isCartOpen, setIsCartOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [activeCategory, setActiveCategory] = useState("ALL");

  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 12;

  const [processing, setProcessing] = useState(false);
  const [orderSuccess, setOrderSuccess] = useState(null);
  const [error, setError] = useState(null);
  const [customerEmail, setCustomerEmail] = useState("");

  const USER_ID = 1;

  const CATEGORIES = ["ALL", "Batman", "Lego", "Star Wars", "Final Fantasy", "Resident Evil"];

  useEffect(() => {
    fetchMixedGames();
    fetchCart();
  }, []);

  const fetchMixedGames = async () => {
    setLoading(true);
    setActiveCategory("ALL");
    setSearchTerm("");
    setCurrentPage(1);

    const terms = ["Lego", "Batman", "Final Fantasy", "Resident Evil"];
    let allGames = [];

    try {
      const responses = await Promise.all(
        terms.map(term => api.get(`/games?title=${term}&limit=15`))
      );

      responses.forEach(res => {
        if (Array.isArray(res.data)) {
          allGames = [...allGames, ...res.data];
        }
      });

      setGames(allGames.sort(() => 0.5 - Math.random()));
      setLoading(false);
    } catch (err) {
      console.error(err);
      setLoading(false);
      setError("Network Error");
    }
  };

  const fetchGames = (term) => {
    if (term === "ALL") {
      fetchMixedGames();
      return;
    }

    setLoading(true);
    setSearchTerm(term);
    setActiveCategory(term);
    setCurrentPage(1);

    api.get(`/games?title=${term}&limit=60`)
      .then(res => {
        setGames(Array.isArray(res.data) ? res.data : []);
        setLoading(false);
      })
      .catch(err => {
        setGames([]);
        setLoading(false);
        setError("Network Error");
      });
  };

  const fetchCart = () => {
    api.get(`/cart/${USER_ID}`)
      .then(res => {
        if (res.data && res.data.items) setCart(res.data.items);
      })
      .catch(() => { });
  };

  const addToCart = (game) => {
    const newItem = { title: game.external, price: parseFloat(game.cheapest) };
    setCart([...cart, newItem]);
    setIsCartOpen(true);

    api.post(`/cart/${USER_ID}?game_title=${encodeURIComponent(game.external)}&price=${game.cheapest}`)
      .catch(() => { });
  };

  const removeItem = (index) => {
    const newCart = [...cart];
    newCart.splice(index, 1);
    setCart(newCart);
  };

  const placeOrder = () => {
    if (cart.length === 0) return;

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!customerEmail || !emailRegex.test(customerEmail)) {
      setError("Please provide a valid email");
      return;
    }

    setProcessing(true);
    setError(null);

    api.post('/orders', { user_id: USER_ID, email: customerEmail })
      .then(res => {
        setOrderSuccess(res.data);
        setCart([]);
        setProcessing(false);
        setIsCartOpen(false);
      })
      .catch(err => {
        setError("Order failed");
        setProcessing(false);
      });
  };

  const getTotal = () => cart.reduce((sum, item) => sum + item.price, 0).toFixed(2);

  const indexOfLastItem = currentPage * itemsPerPage;
  const indexOfFirstItem = indexOfLastItem - itemsPerPage;
  const currentGames = games.slice(indexOfFirstItem, indexOfLastItem);
  const totalPages = Math.ceil(games.length / itemsPerPage);

  return (
    <div className="container pb-5">

      <div className="d-flex flex-column align-items-center pt-5 mb-4">
        <h1 className="display-3 fw-bold mb-4" style={{
          background: 'linear-gradient(to right, #7b2cbf, #9d4edd)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent'
        }}>
          GameStore
        </h1>

        <div className="d-flex flex-wrap justify-content-center gap-2 mb-4">
          {CATEGORIES.map(cat => (
            <button
              key={cat}
              onClick={() => fetchGames(cat)}
              className={`btn btn-sm rounded-pill px-3 py-2 fw-bold transition-all ${activeCategory === cat ? 'btn-primary' : 'text-secondary'}`}
              style={{
                backgroundColor: activeCategory === cat ? '' : 'rgba(255,255,255,0.05)',
                border: '1px solid rgba(255,255,255,0.1)'
              }}
            >
              {cat === "ALL" ? "ALL GAMES" : cat.toUpperCase()}
            </button>
          ))}
        </div>

        <div className="input-group shadow-lg" style={{ maxWidth: '600px' }}>
          <span className="input-group-text bg-dark border-secondary text-secondary">🔍</span>
          <input
            type="text"
            className="form-control bg-dark text-white border-secondary py-3"
            placeholder="Search catalog..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && fetchGames(searchTerm)}
          />
        </div>
      </div>

      {orderSuccess && (
        <div className="alert alert-success w-75 mx-auto text-center shadow-lg py-4 mb-5" style={{ background: 'rgba(25, 135, 84, 0.2)', border: '1px solid #198754', color: '#75b798' }}>
          <h2 className="mb-3">🎉</h2>
          <h4 className="fw-bold">Order #{orderSuccess.id} Confirmed!</h4>
          <p className="mb-3">Receipt sent to <span className="text-white fw-bold">{customerEmail}</span></p>
          <button className="btn btn-success" onClick={() => setOrderSuccess(null)}>Continue</button>
        </div>
      )}

      {error && (
        <div className="alert alert-danger w-75 mx-auto text-center" role="alert">
          {error}
          <button type="button" className="btn-close btn-close-white float-end" onClick={() => setError(null)}></button>
        </div>
      )}

      {loading ? (
        <div className="text-center py-5">
          <div className="spinner-border text-primary" style={{ width: '3rem', height: '3rem' }} role="status"></div>
        </div>
      ) : (
        <>
          <div className="row g-4 px-2 px-md-4">
            {currentGames.map((game, index) => (
              <div className="col-lg-3 col-md-4 col-sm-6" key={`${game.gameID}-${index}`}>
                <div className="card game-card h-100">
                  <div className="position-relative" style={{ height: '240px', overflow: 'hidden' }}>
                    <img src={game.thumb} className="w-100 h-100" alt={game.external}
                      style={{ objectFit: 'cover' }} />
                    <div className="position-absolute bottom-0 start-0 w-100 p-3"
                      style={{ background: 'linear-gradient(to top, rgba(15,16,22, 1), transparent)' }}>
                      <h6 className="card-title text-white mb-0 text-truncate">{game.external}</h6>
                    </div>
                  </div>
                  <div className="card-body d-flex align-items-end justify-content-between pt-0 pb-3">
                    <div>
                      <small className="text-uppercase text-secondary" style={{ fontSize: '0.7rem' }}>Best Price</small>
                      <div className="fw-bold fs-4 text-primary">${game.cheapest}</div>
                    </div>
                    <button
                      className="btn btn-sm btn-outline-light rounded-circle border-0 d-flex align-items-center justify-content-center"
                      style={{ width: '40px', height: '40px', background: 'rgba(255,255,255,0.1)' }}
                      onClick={() => addToCart(game)}
                    >
                      <span className="fs-5">+</span>
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {totalPages > 1 && (
            <div className="d-flex justify-content-center mt-5 align-items-center gap-2">
              <button
                className="btn btn-outline-secondary btn-sm"
                onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                disabled={currentPage === 1}
              >
                &laquo;
              </button>
              <span className="text-secondary mx-2">Page {currentPage} of {totalPages}</span>
              <button
                className="btn btn-outline-secondary btn-sm"
                onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                disabled={currentPage === totalPages}
              >
                &raquo;
              </button>
            </div>
          )}
        </>
      )}

      {!isCartOpen && cart.length > 0 && (
        <div className="cart-fab animate__animated animate__bounceIn" onClick={() => setIsCartOpen(true)}>
          🛒
          <div className="cart-badge-count">{cart.length}</div>
        </div>
      )}

      {isCartOpen && (
        <>
          <div className="cart-overlay" onClick={() => setIsCartOpen(false)}></div>

          <div className="cart-drawer p-4">
            <div className="d-flex justify-content-between align-items-center mb-4">
              <h3 className="fw-bold m-0">Your Bag</h3>
              <button className="btn btn-link text-white text-decoration-none fs-4 p-0" onClick={() => setIsCartOpen(false)}>&times;</button>
            </div>

            <div className="flex-grow-1 overflow-auto custom-scroll pe-2">
              {cart.length === 0 ? (
                <div className="text-center text-secondary mt-5">
                  <p className="fs-1">🍃</p>
                  <p>Empty</p>
                </div>
              ) : (
                cart.map((item, idx) => (
                  <div key={idx} className="cart-item d-flex justify-content-between align-items-center animate__animated animate__fadeInRight" style={{ animationDelay: `${idx * 0.05}s` }}>
                    <div className="d-flex flex-column text-truncate me-3">
                      <span className="fw-bold text-white text-truncate">{item.title}</span>
                      <small className="text-secondary">${item.price}</small>
                    </div>
                    <button className="btn-remove" onClick={() => removeItem(idx)} title="Remove">&times;</button>
                  </div>
                ))
              )}
            </div>

            {cart.length > 0 && (
              <div className="mt-4 pt-3 border-top border-secondary">
                <div className="d-flex justify-content-between mb-3">
                  <span className="text-secondary">Subtotal</span>
                  <span className="fw-bold fs-4">${getTotal()}</span>
                </div>

                <div className="mb-3">
                  <input
                    type="email"
                    className="modern-input"
                    placeholder="name@example.com"
                    value={customerEmail}
                    onChange={(e) => setCustomerEmail(e.target.value)}
                  />
                </div>

                <button
                  className="btn btn-primary w-100 py-3 rounded-3 fw-bold shadow-lg"
                  onClick={placeOrder}
                  disabled={processing}
                >
                  {processing ? "Processing..." : "Checkout"}
                </button>
              </div>
            )}
          </div>
        </>
      )}

    </div>
  );
}

export default App;
