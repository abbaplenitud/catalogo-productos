import products from "./products";

const categories = [
  "Todos",
  ...new Set(products.map((product) => product.category))
];

export default categories;
