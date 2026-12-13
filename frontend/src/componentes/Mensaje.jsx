/** Aviso de éxito o de error. tipo: "exito" | "error" | "info" */
export default function Mensaje({ tipo = "info", children }) {
  if (!children) return null;
  return (
    <div className={`mensaje mensaje-${tipo}`} role={tipo === "error" ? "alert" : "status"}>
      {children}
    </div>
  );
}
