export default function WhatsAppButton({ productName }) {
  const phoneNumber = "59895668742"; // tu número real acá

  const message = `Hola, me interesa el producto: ${productName}`;

  const link = `https://wa.me/${phoneNumber}?text=${encodeURIComponent(
    message
  )}`;

  return (
    <a
      href={link}
      target="_blank"
      rel="noopener noreferrer"
      className="whatsapp-btn"
    >
      Comprar por WhatsApp
    </a>
  );
}
