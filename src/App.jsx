import { useEffect, useState } from "react";
import Header from "./components/Header";
import Categories from "./components/Categories";
import Home from "./pages/Home";
import Login from "./components/Login";

function App() {
  const [activeCategory, setActiveCategory] = useState("Todos");
  const [isAdmin, setIsAdmin] = useState(false);
  
  useEffect(() => {
    const savedAdmin = localStorage.getItem("isAdmin");
    if (savedAdmin === "true") {
      setIsAdmin(true);
    }
  }, []);

  return (
    <>
      <Header />

      {!isAdmin ? (
        <Login onLogin={setIsAdmin} />
      ) : (
        <>
          <Categories
            activeCategory={activeCategory}
            onChangeCategory={setActiveCategory}
          />
          <Home activeCategory={activeCategory} isAdmin={isAdmin} />
        </>
      )}
    </>
  );
}

export default App;
