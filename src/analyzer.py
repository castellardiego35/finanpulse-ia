from pathlib import Path
import pandas as pd

try:
    from src.models import Transaccion, GastoFijo, GastoVariable
except ImportError:
    from models import Transaccion, GastoFijo, GastoVariable


class GestorFinanciero:
    """Administra el archivo CSV con Pandas y convierte cada fila en objetos POO."""

    def __init__(self, ruta_csv: str | Path | None = None):
        if ruta_csv is None:
            self.ruta_csv = Path(__file__).resolve().parent.parent / "data" / "movimientos.csv"
        else:
            self.ruta_csv = Path(ruta_csv)

        self.df = pd.DataFrame()
        self.transacciones: list[Transaccion] = []
        self.cargar_datos()

    def cargar_datos(self):
        """Lee el CSV con Pandas y crea objetos GastoFijo o GastoVariable."""
        self.df = pd.read_csv(self.ruta_csv)
        self.transacciones.clear()

        for _, fila in self.df.iterrows():
            tipo = str(fila["tipo"]).strip().lower()
            if tipo == "fijo":
                obj = GastoFijo(fila["fecha"], fila["descripcion"], fila["categoria"], fila["monto"])
            else:
                obj = GastoVariable(fila["fecha"], fila["descripcion"], fila["categoria"], fila["monto"])
            self.transacciones.append(obj)

    def agregar_movimiento(self, fecha: str, descripcion: str, categoria: str, tipo: str, monto: float):
        """Valida usando POO, guarda en el CSV y recarga los datos."""
        nuevo = (
            GastoFijo(fecha, descripcion, categoria, monto)
            if tipo.lower() == "fijo"
            else GastoVariable(fecha, descripcion, categoria, monto)
        )

        nueva_fila = pd.DataFrame([{
            "fecha": nuevo.fecha,
            "descripcion": nuevo.descripcion,
            "categoria": nuevo.categoria,
            "tipo": "Fijo" if isinstance(nuevo, GastoFijo) else "Variable",
            "monto": nuevo.monto
        }])

        self.df = pd.concat([self.df, nueva_fila], ignore_index=True)
        self.df.to_csv(self.ruta_csv, index=False)
        self.transacciones.append(nuevo)

    def obtener_resumen(self) -> dict:
        """Calcula métricas clave usando Pandas y polimorfismo."""
        total = float(self.df["monto"].sum())
        por_categoria = self.df.groupby("categoria")["monto"].sum().sort_values(ascending=False)
        por_tipo = self.df.groupby("tipo")["monto"].sum()

        alertas = [
            f"{t.descripcion} (${t.monto:,.0f}) -> {t.evaluar_impacto()}"
            for t in self.transacciones
            if "Alerta" in t.evaluar_impacto()
        ]

        return {
            "total": total,
            "total_fijo": float(por_tipo.get("Fijo", 0)),
            "total_variable": float(por_tipo.get("Variable", 0)),
            "por_categoria": por_categoria,
            "alertas": alertas
        }


if __name__ == "__main__":
    gestor = GestorFinanciero()
    resumen = gestor.obtener_resumen()

    print(f"Total gastado: ${resumen['total']:,.0f}")
    print(f"Fijos: ${resumen['total_fijo']:,.0f} | Variables: ${resumen['total_variable']:,.0f}")
    print("\nGasto por categoría:")
    print(resumen["por_categoria"])
    print("\nAlertas detectadas por POO:")
    for alerta in resumen["alertas"]:
        print(" -", alerta)