const TAMANOS = [5, 10, 20, 50];

/** Paginación de los listados: usa count de la API y los parámetros page y page_size. */
export default function Paginacion({ pagina, tamano, total, onPagina, onTamano }) {
  const paginas = Math.max(1, Math.ceil(total / tamano));
  return (
    <div className="paginacion">
      <span>
        {total} resultado{total === 1 ? "" : "s"} · página {pagina} de {paginas}
      </span>
      <div className="paginacion-controles">
        <button type="button" onClick={() => onPagina(pagina - 1)} disabled={pagina <= 1}>
          ‹ Anterior
        </button>
        <button type="button" onClick={() => onPagina(pagina + 1)} disabled={pagina >= paginas}>
          Siguiente ›
        </button>
        <label>
          Por página{" "}
          <select value={tamano} onChange={(e) => onTamano(Number(e.target.value))}>
            {TAMANOS.map((t) => (
              <option key={t} value={t}>
                {t}
              </option>
            ))}
          </select>
        </label>
      </div>
    </div>
  );
}
