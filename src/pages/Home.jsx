import ProductList from "../components/ProductList";
import AdminPanel from "../components/AdminPanel";

export default function Home({ activeCategory, isAdmin }) {
  return (
    <main>
      {isAdmin && <AdminPanel />}
      <ProductList activeCategory={activeCategory} />
    </main>
  );
}