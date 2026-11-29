// Local development uses separate ports. Deployed frontend uses same-origin ingress paths.
const local = ['localhost', '127.0.0.1'].includes(location.hostname) && location.port === '8080';
const base = port => local ? `http://localhost:${port}` : '';
const uid = 1;
let products = [];
const message = document.querySelector('#message');
async function api(port, path, options) {
  const response = await fetch(base(port) + path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  return data;
}
async function refreshCart() {
  const cart = await api(5003, `/api/cart/${uid}`);
  const node = document.querySelector('#cart');
  node.replaceChildren();
  let total = 0;
  for (const [id, qty] of Object.entries(cart)) {
    const p = products.find(p => p.id === Number(id));
    if (!p) continue;
    total += p.price * qty;
    const line = document.createElement('p');
    line.textContent = `${p.name} × ${qty}`;
    node.append(line);
  }
  const line = document.createElement('strong');
  line.textContent = `Total: $${total.toFixed(2)}`;
  node.append(line);
}
async function init() {
  products = await api(5001, '/api/products');
  const user = await api(5002, `/api/users/${uid}`);
  document.querySelector('#user').textContent = user.name;
  for (const p of products) {
    const card = document.createElement('article'); card.className = 'product';
    const icon = document.createElement('div'); icon.className = 'emoji'; icon.textContent = p.icon;
    const title = document.createElement('h3'); title.textContent = p.name;
    const price = document.createElement('p'); price.textContent = `$${p.price.toFixed(2)}`;
    const button = document.createElement('button'); button.textContent = 'Add to cart';
    button.onclick = async () => { try { await api(5003, `/api/cart/${uid}`, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({product_id:p.id,quantity:1})}); await refreshCart(); message.textContent='Added to cart'; } catch(e) { message.textContent=e.message; } };
    card.append(icon,title,price,button); document.querySelector('#products').append(card);
  }
  await refreshCart();
}
document.querySelector('#checkout').onclick = async event => {
  event.target.disabled = true;
  try { const order = await api(5004,'/api/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({user_id:uid})}); message.textContent=`Order ${order.id} created — $${order.total}`; await refreshCart(); }
  catch(e) { message.textContent=e.message; }
  finally { event.target.disabled=false; }
};
init().catch(e => message.textContent=e.message);
