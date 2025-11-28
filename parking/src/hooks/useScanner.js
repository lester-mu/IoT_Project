import { useEffect } from "react";

export default function useScanner(onScan) {
  useEffect(() => {
    let buffer = "";
    let timeout;

    const handleKeyPress = (e) => {
      // Solo caracteres imprimibles
      if (e.key.length === 1) {
        buffer += e.key;
      }

      // Enter = código completo
      if (e.key === "Enter") {
        if (buffer.length > 0) {
          onScan(buffer);
          buffer = "";
        }
        return;
      }

      // Reset automático si deja de escribir
      clearTimeout(timeout);
      timeout = setTimeout(() => (buffer = ""), 70);
    };

    window.addEventListener("keypress", handleKeyPress);
    return () => window.removeEventListener("keypress", handleKeyPress);
  }, [onScan]);
}
