import { createContext, useContext, useState } from "react";
import { ROLES } from "../auth/roles";

const AuthContext = createContext();

export function AuthProvider({ children }) {
  // 🔥 ACÁ CAMBIÁS EL ROL PARA PROBAR
  const [role] = useState(ROLES.ADMIN);
  // ROLES.USER | ROLES.POWER | ROLES.ADMIN

  return (
    <AuthContext.Provider value={{ role }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
