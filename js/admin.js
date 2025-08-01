// Admin panel logic for Dynamic Services
// Store products in localStorage and display them as cards

document.addEventListener('DOMContentLoaded', function () {
  const form = document.getElementById('productForm');
  const productList = document.getElementById('productList');

  function getProducts() {
    return JSON.parse(localStorage.getItem('ds_products') || '[]');
  }

  function saveProducts(products) {
    localStorage.setItem('ds_products', JSON.stringify(products));
  }

  function renderProducts() {
    const products = getProducts();
    productList.innerHTML = '';
    products.forEach((p, idx) => {
      const card = document.createElement('div');
      card.className = 'bg-white rounded-lg shadow p-4 flex flex-col items-center';
      card.innerHTML = `
        <img src="${p.image}" alt="${p.name}" class="h-20 mb-2 rounded">
        <h3 class="font-semibold text-lg mb-1">${p.name}</h3>
        <p class="text-blue-600 font-bold mb-1">₹${p.price}</p>
        <p class="text-gray-600 text-sm mb-2">${p.desc}</p>
        <button data-idx="${idx}" class="delete-btn text-xs text-red-500 hover:underline">Delete</button>
      `;
      card.querySelector('.delete-btn').onclick = function() {
        const products = getProducts();
        products.splice(idx, 1);
        saveProducts(products);
        renderProducts();
      };
      productList.appendChild(card);
    });
  }

  form.onsubmit = function (e) {
    e.preventDefault();
    const name = document.getElementById('productName').value;
    const price = document.getElementById('productPrice').value;
    const desc = document.getElementById('productDesc').value;
    const imageInput = document.getElementById('productImage');
    const file = imageInput.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = function (evt) {
      const image = evt.target.result;
      const products = getProducts();
      products.push({ name, price, desc, image });
      saveProducts(products);
      renderProducts();
      form.reset();
    };
    reader.readAsDataURL(file);
  };

  renderProducts();
});
