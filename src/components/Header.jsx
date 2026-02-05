const Header = () => {
  return (
    <header className="header">
      <div className="header-inner">
        <div className="logo-title">
          <img
            src="../../public/Abba.png"
            alt="ABBA Plenitud"
            className="logo"
          />
        </div>

        <div className="auth-buttons">
          <button className="btn-outline">Iniciar sesión</button>
          <button className="btn-primary">Registrarse</button>
        </div>
      </div>
    </header>
  );
};

export default Header;
