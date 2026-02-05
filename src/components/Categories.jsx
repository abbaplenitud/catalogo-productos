import categories from "../data/categories";

export default function Categories({ activeCategory, onChangeCategory }) {
  return (
    <section className="categories">
      {categories.map((cat) => (
        <button
          key={cat}
          className={`category-button ${
            activeCategory === cat ? "active" : ""
          }`}
          onClick={() => onChangeCategory(cat)}
        >
          {cat}
        </button>
      ))}
    </section>
  );
}
