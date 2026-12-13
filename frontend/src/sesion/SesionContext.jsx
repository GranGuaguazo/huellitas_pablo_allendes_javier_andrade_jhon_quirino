import { createContext, useCallback, useContext, useEffect, useState } from "react";

import { api, registrarSesionPerdida } from "../api.js";
import { puede } from "./permisos.js";

const SesionContext = createContext(null);

export function SesionProvider({ children }) {
  const [usuario, setUsuario] = useState(null);
  const [cargando, setCargando] = useState(true);

  // Al recargar la página la sesión se recupera con /auth/me/: si la cookie
  // auth_token sigue siendo válida, el backEnd responde con el usuario y su rol.
  useEffect(() => {
    registrarSesionPerdida(() => setUsuario(null));
    api("/auth/me/")
      .then(setUsuario)
      .catch(() => setUsuario(null))
      .finally(() => setCargando(false));
  }, []);

  const iniciarSesion = useCallback(async (username, password) => {
    const datos = await api("/auth/login/", { method: "POST", body: { username, password } });
    setUsuario(datos);
    return datos;
  }, []);

  const cerrarSesion = useCallback(async () => {
    try {
      await api("/auth/logout/", { method: "POST" });
    } finally {
      setUsuario(null);
    }
  }, []);

  const valor = {
    usuario,
    cargando,
    iniciarSesion,
    cerrarSesion,
    puede: (accion, recurso) => puede(usuario, accion, recurso),
  };
  return <SesionContext.Provider value={valor}>{children}</SesionContext.Provider>;
}

export function useSesion() {
  return useContext(SesionContext);
}
