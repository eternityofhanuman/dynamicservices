// QR Generator for UPI Payment
// Uses QRCode.js (https://davidshimjs.github.io/qrcodejs/)

function generateUPIQR(upiId, payeeName, amount, txnNote, targetId) {
  const upiUrl = `upi://pay?pa=${upiId}&pn=${encodeURIComponent(payeeName)}&am=${amount}&tn=${encodeURIComponent(txnNote)}`;
  const qrContainer = document.getElementById(targetId);
  qrContainer.innerHTML = '';
  new QRCode(qrContainer, {
    text: upiUrl,
    width: 200,
    height: 200,
    colorDark: "#000000",
    colorLight: "#ffffff",
    correctLevel: QRCode.CorrectLevel.H
  });
}
