import { useState } from "react";
import products from "../data/products";
import { getWhatsAppLink } from "../utils/whatsapp";

const Productos = () => {
  const categories = ["Todos", ...new Set(products.map(p => p.category))];
  const [selectedCategory, setSelectedCategory] = useState("Todos");

  const filteredProducts =
    selectedCategory === "Todos"
      ? products
      : products.filter(p => p.category === selectedCategory);

  return (
    <div>
      {/* Barra de categorías */}
      <div
        style={{
          backgroundColor: "#CFDDB9",
          padding: "12px",
          display: "flex",
          gap: "12px",
          justifyContent: "center",
          color: "white"
        }}
      >
        {categories.map((cat) => {
  const isActive = cat === selectedCategory;

  return (
    <button
      key={cat}
      onClick={() => setSelectedCategory(cat)}
      onMouseEnter={(e) => {
        e.target.style.backgroundColor = "#E3C577";
        e.target.style.color = "#ffffff";
      }}
      onMouseLeave={(e) => {
        if (!isActive) {
          e.target.style.backgroundColor = "transparent";
          e.target.style.color = "#000000";
        }
      }}
      style={{
        backgroundColor: isActive ? "#E3C577" : "transparent",
        color: isActive ? "#ffffff" : "#000000",
        border: "none",
        padding: "6px 12px",
        borderRadius: "60px",
        cursor: "pointer",
        fontWeight: isActive ? "bold" : "normal",
        transition: "all 0.25s ease"
      }}
    >
      {cat}
    </button>
  );
})}

      </div>

      {/* Productos */}
      <div style={{ padding: "16px" }}>
        {filteredProducts.map(product => (
          <div key={product.id}>
            <img src={product.image} alt={product.name} width={200} />
            <h3>{product.name}</h3>
            <p>${product.price}</p>

            <a
  href={getWhatsAppLink(product.name)}
  target="_blank"
  rel="noopener noreferrer"
  style={{
    display: "inline-block",
    marginTop: "8px",
    backgroundColor: "#25D366",
    color: "white",
    padding: "10px 16px",
    borderRadius: "60px",
    textDecoration: "none",
    fontWeight: "bold",
    transition: "all 0.25s ease"
  }}
  onMouseEnter={(e) => {
    e.target.style.backgroundColor = "#1EBE5D";
  }}
  onMouseLeave={(e) => {
    e.target.style.backgroundColor = "#25D366";
  }}
>
  Comprar por WhatsApp
</a>

          </div>
        ))}
      </div>
    </div>
  );
};

export default Productos;
