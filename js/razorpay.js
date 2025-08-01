// Razorpay integration for Dynamic Services products page
// Replace 'test_key_here' with your real Razorpay test/live key

document.addEventListener('DOMContentLoaded', function () {
  const buyButtons = document.querySelectorAll('.buy-now-btn');
  buyButtons.forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      const price = btn.getAttribute('data-price');
      const name = btn.getAttribute('data-name');
      const options = {
        key: 'test_key_here', // Razorpay test key
        amount: parseInt(price) * 100, // in paise
        currency: 'INR',
        name: 'Dynamic Services',
        description: name,
        image: 'images/logo.png',
        handler: function (response) {
          alert('Payment successful! Payment ID: ' + response.razorpay_payment_id);
        },
        prefill: {
          name: '',
          email: ''
        },
        theme: {
          color: '#2563eb'
        }
      };
      const rzp = new Razorpay(options);
      rzp.open();
    });
  });
});
