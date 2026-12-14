import { Navigate, Route, Routes } from "react-router-dom";

import Layout from "./componentes/Layout.jsx";
import RutaProtegida from "./componentes/RutaProtegida.jsx";
import AtencionDetalle from "./paginas/atenciones/AtencionDetalle.jsx";
import AtencionesLista from "./paginas/atenciones/AtencionesLista.jsx";
import AtencionNueva from "./paginas/atenciones/AtencionNueva.jsx";
import DuenoFormulario from "./paginas/duenos/DuenoFormulario.jsx";
import DuenosLista from "./paginas/duenos/DuenosLista.jsx";
import Inicio from "./paginas/Inicio.jsx";
import Login from "./paginas/Login.jsx";
import MascotaFormulario from "./paginas/mascotas/MascotaFormulario.jsx";
import MascotasLista from "./paginas/mascotas/MascotasLista.jsx";
import ReporteIngresos from "./paginas/reportes/ReporteIngresos.jsx";
import ServicioFormulario from "./paginas/servicios/ServicioFormulario.jsx";
import ServiciosLista from "./paginas/servicios/ServiciosLista.jsx";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />

      {/* Todo lo de adentro exige sesión */}
      <Route element={<RutaProtegida />}>
        <Route element={<Layout />}>
          <Route index element={<Inicio />} />
          <Route path="atenciones" element={<AtencionesLista />} />
          <Route path="atenciones/nueva" element={<AtencionNueva />} />
          <Route path="atenciones/:id" element={<AtencionDetalle />} />
          <Route path="reportes/ingresos" element={<ReporteIngresos />} />
          {/* Pantallas de las entidades maestras (Pablo y Jhon) */}
          <Route path="duenos" element={<DuenosLista />} />
          <Route path="duenos/nuevo" element={<DuenoFormulario />} />
          <Route path="duenos/:id" element={<DuenoFormulario />} />
          <Route path="mascotas" element={<MascotasLista />} />
          <Route path="mascotas/nueva" element={<MascotaFormulario />} />
          <Route path="mascotas/:id" element={<MascotaFormulario />} />
          <Route path="servicios" element={<ServiciosLista />} />
          <Route path="servicios/nuevo" element={<ServicioFormulario />} />
          <Route path="servicios/:id" element={<ServicioFormulario />} />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
