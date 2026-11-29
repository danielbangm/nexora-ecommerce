# Nexora — Kubernetes lab application

Application source only. Python 3.10+ recommended. In VS Code create a virtual environment and install each service's requirements (or install all four into one environment). Run `python app.py` in each service directory in separate terminals. Run `python -m http.server 8080` in frontend/ and open http://localhost:8080.

Ports: product 5001, user 5002, cart 5003, order 5004. Each backend has GET /health. Frontend local development uses localhost API ports; deployed mode expects same-origin ingress routes /api/products, /api/users, /api/cart, /api/orders (prefix routing, no rewrite). Order service needs PRODUCT_URL, USER_URL, CART_URL set to internal service URLs in Kubernetes. PORT can override each backend port.

Demo only: one fixed customer, no authentication or payment processing, permissive CORS, in-memory carts/orders, no durable database or transactional checkout. Run one cart and order replica until adding shared persistence; product/user are stateless. Flask development server is for local testing; use a production WSGI server when containerizing. No Dockerfiles, Terraform, Helm or Argo CD supplied intentionally.
