import { useState } from "react";

export default function Login({ onLogin }) {
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();

    if (password === "admin123") {
      localStorage.setItem("isAdmin", "true");
      onLogin(true);
    } else {
      setError("Contraseña incorrecta");
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      style={{
        maxWidth: "320px",
        margin: "40px auto",
        padding: "20px",
        borderRadius: "12px",
        background: "#f4f4f4",
        boxShadow: "0 4px 10px rgba(0,0,0,0.1)"
      }}
    >
      <h3>Login Administrador</h3>

      <input
        type="password"
        placeholder="Contraseña"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        style={{
          width: "100%",
          padding: "10px",
          marginTop: "10px"
        }}
      />

      {error && (
        <p style={{ color: "red", marginTop: "8px" }}>{error}</p>
      )}

      <button
        type="submit"
        style={{
          width: "100%",
          marginTop: "12px",
          padding: "10px"
        }}
      >
        Ingresar
      </button>
    </form>
  );
}
