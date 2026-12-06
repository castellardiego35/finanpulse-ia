class Transaccion:
    """Clase base que representa cualquier movimiento de dinero."""

    def __init__(self, fecha: str, descripcion: str, categoria: str, monto: float):
        self.fecha = str(fecha).strip()
        self.descripcion = str(descripcion).strip()
        self.categoria = str(categoria).strip()
        self._monto = 0.0
        self.monto = monto

    @property
    def monto(self) -> float:
        return self._monto

    @monto.setter
    def monto(self, valor: float):
        if float(valor) <= 0:
            raise ValueError("El monto debe ser mayor a 0.")
        self._monto = float(valor)

    def evaluar_impacto(self) -> str:
        return "Impacto general."

    def __str__(self) -> str:
        return f"[{self.fecha}] {self.descripcion} ({self.categoria}) -> ${self.monto:,.0f}"


class GastoFijo(Transaccion):
    def evaluar_impacto(self) -> str:
        return "Obligatorio: difícil de recortar este mes."


class GastoVariable(Transaccion):
    def evaluar_impacto(self) -> str:
        if self.monto > 50000:
            return "Alerta: gasto variable alto, revisa si era necesario."
        return "Recortable: gasto cotidiano manejable."