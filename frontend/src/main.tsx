import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { InspectPage } from "./pages/InspectPage";
import "./styles/global.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <InspectPage />
  </StrictMode>,
);
