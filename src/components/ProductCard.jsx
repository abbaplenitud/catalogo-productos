export default function ProductCard({ product }) {
  const phoneNumber = "59895668742"; // ← poné tu número real SIN + ni espacios

  const message = `Hola! 
Quisiera consultar por el producto: ${product.name}
Precio: $${product.price}`;

  const whatsappUrl = `https://wa.me/${phoneNumber}?text=${encodeURIComponent(
    message
  )}`;

  return (
    <article className="product-card">
      <img
        src={product.image}
        alt={product.name}
        className="product-image"
      />

      <div className="product-content">
        <h3 className="product-title">{product.name}</h3>
        <p className="product-price">${product.price}</p>

        <a
          href={whatsappUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="whatsapp-btn"
        >
          Comprar por WhatsApp
        </a>
      </div>
    </article>
  );
}
