export default function AdminPanel() {
  const logout = () => {
    localStorage.removeItem("isAdmin");
    window.location.reload();
  };

  return (
    <div
      style={{
        position: "sticky",
        top: "10px",
        maxWidth: "1100px",
        margin: "10px auto",
        padding: "16px",
        borderRadius: "14px",
        background: "linear-gradient(90deg, #E3C577, #00000000)",
        boxShadow: "0 4px 12px #72633d",    }}
    >
      <h3>Panel de Control</h3>

      <button
        onClick={logout}
        style={{
          marginTop: "10px",
          background: "#d33",
          color: "white",
          padding: "8px 12px",
          borderRadius: "6px"
        }}
      >
        Cerrar sesión
      </button>
    </div>
  );
}
