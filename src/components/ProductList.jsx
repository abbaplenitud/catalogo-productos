import products from "../data/products";
import ProductCard from "./ProductCard";

export default function ProductList({ activeCategory }) {
  const filteredProducts =
    activeCategory === "Todos"
      ? products
      : products.filter(
          (p) => p.category === activeCategory
        );

  return (
    <section className="products-grid">
      {filteredProducts.map((product) => (
        <ProductCard
          key={product.name}
          product={product}
        />
      ))}
    </section>
  );
}
