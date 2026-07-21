# ===================================================
# Nombre del estudiante: Diana Sofia Rodriguez
# Grupo: 213023A_2202
# Programa: Ingenieria de Sistemas
# Código Fuente: autoría propia
# ===================================================

"""
==========================================================================
 CAZADOR DE CONTRASEÑAS
 Juego interactivo en Python - Programación Orientada a Objetos
==========================================================================

Reglas del juego:
- El jugador indica la longitud deseada para la contraseña (mínimo 8).
- El sistema genera una contraseña ALEATORIA que debe cumplir:
    * al menos 1 letra mayúscula
    * al menos 1 letra minúscula
    * al menos 1 número
    * al menos 1 carácter especial de: ¿¡?=)(/¨*+-%&$#!
    * ningún carácter repetido
- Si la contraseña generada es válida, se abre un cofre aleatorio
  (Común, Raro o Legendario) que otorga puntos positivos.
- Si la contraseña generada resulta inválida (esto puede ocurrir de
  forma aleatoria, simulando una falla del "generador de contraseñas"),
  se abre un Cofre Maldito que resta puntos.
- Todos los errores de entrada del usuario (longitud no numérica,
  longitud menor a 8, etc.) se gestionan con excepciones personalizadas.
==========================================================================
"""

import random
import string


# ==========================================================================
# EXCEPCIONES PERSONALIZADAS
# ==========================================================================

class ErrorCazadorContrasenas(Exception):
    """Excepción base para todos los errores propios del juego."""
    pass


class LongitudInvalidaError(ErrorCazadorContrasenas):
    """Se lanza cuando la longitud ingresada es menor al mínimo permitido
    o no es alcanzable con el conjunto de caracteres disponible."""
    pass


class EntradaNoNumericaError(ErrorCazadorContrasenas):
    """Se lanza cuando el usuario ingresa un valor que no puede
    convertirse a un número entero."""
    pass


class ContrasenaInvalidaError(ErrorCazadorContrasenas):
    """Se lanza cuando la contraseña generada no cumple con las
    condiciones obligatorias (mayúscula, minúscula, número,
    carácter especial, sin repetidos)."""
    pass


# ==========================================================================
# CLASE CONTRASEÑA
# ==========================================================================

class Contrasena:
    """Encargada de generar y validar contraseñas aleatorias."""

    MAYUSCULAS = string.ascii_uppercase
    MINUSCULAS = string.ascii_lowercase
    NUMEROS = string.digits
    ESPECIALES = "¿¡?=)(/¨*+-%&$#!"

    # Probabilidad de que el "generador" falle a propósito y produzca
    # una contraseña defectuosa (esto es lo que da lugar a los cofres
    # malditos dentro del juego).
    PROBABILIDAD_FALLA = 0.25

    def __init__(self, longitud: int):
        self._validar_longitud_construccion(longitud)
        self.longitud = longitud
        self.valor = None

    def _validar_longitud_construccion(self, longitud: int):
        pool_total = len(self.MAYUSCULAS) + len(self.MINUSCULAS) + \
            len(self.NUMEROS) + len(self.ESPECIALES)
        if longitud < 8:
            raise LongitudInvalidaError(
                "La longitud debe ser de al menos 8 caracteres."
            )
        if longitud > pool_total:
            raise LongitudInvalidaError(
                f"La longitud máxima posible sin repetir caracteres "
                f"es {pool_total}."
            )

    def generar(self) -> str:
        """Genera una contraseña aleatoria. Con una probabilidad definida
        por PROBABILIDAD_FALLA, el generador 'falla' intencionalmente
        (omitiendo una categoría obligatoria o repitiendo un carácter),
        lo que da lugar a una contraseña inválida dentro del juego."""

        fallar = random.random() < self.PROBABILIDAD_FALLA

        categorias = [self.MAYUSCULAS, self.MINUSCULAS,
                      self.NUMEROS, self.ESPECIALES]

        if not fallar:
            # --- Generación válida ---
            obligatorios = [random.choice(cat) for cat in categorias]
            pool_completo = ''.join(categorias)
            restantes_pool = [c for c in pool_completo if c not in obligatorios]
            faltan = self.longitud - len(obligatorios)
            extra = random.sample(restantes_pool, faltan)
            caracteres = obligatorios + extra
            random.shuffle(caracteres)
            self.valor = ''.join(caracteres)
        else:
            # --- Generación defectuosa (a propósito) ---
            modo_falla = random.choice(["categoria_faltante", "repetido"])

            if modo_falla == "categoria_faltante":
                # Omite una de las categorías obligatorias
                categoria_omitida = random.choice(range(len(categorias)))
                categorias_usadas = [c for i, c in enumerate(categorias)
                                      if i != categoria_omitida]
                pool_completo = ''.join(categorias_usadas)
                caracteres = random.sample(
                    pool_completo, min(self.longitud, len(pool_completo))
                )
                # Si el pool no alcanza la longitud, se rellena repitiendo
                while len(caracteres) < self.longitud:
                    caracteres.append(random.choice(pool_completo))
                random.shuffle(caracteres)
                self.valor = ''.join(caracteres)
            else:
                # Genera una contraseña válida y luego duplica un carácter
                obligatorios = [random.choice(cat) for cat in categorias]
                pool_completo = ''.join(categorias)
                restantes_pool = [c for c in pool_completo if c not in obligatorios]
                faltan = max(self.longitud - len(obligatorios) - 1, 0)
                extra = random.sample(restantes_pool, faltan)
                caracteres = obligatorios + extra
                random.shuffle(caracteres)
                # Duplicamos un carácter ya existente para violar la regla
                duplicado = random.choice(caracteres)
                caracteres.append(duplicado)
                self.valor = ''.join(caracteres[:self.longitud + 1])

        return self.valor

    def validar(self) -> bool:
        """Valida que self.valor cumpla todas las condiciones.
        Lanza ContrasenaInvalidaError con un mensaje descriptivo si
        alguna condición falla."""

        if self.valor is None:
            raise ContrasenaInvalidaError("No se ha generado ninguna contraseña.")

        errores = []

        if len(self.valor) < 8:
            errores.append("longitud menor a 8 caracteres")

        if not any(c in self.MAYUSCULAS for c in self.valor):
            errores.append("falta al menos una letra mayúscula")

        if not any(c in self.MINUSCULAS for c in self.valor):
            errores.append("falta al menos una letra minúscula")

        if not any(c in self.NUMEROS for c in self.valor):
            errores.append("falta al menos un número")

        if not any(c in self.ESPECIALES for c in self.valor):
            errores.append("falta al menos un carácter especial")

        if len(set(self.valor)) != len(self.valor):
            errores.append("contiene caracteres repetidos")

        if errores:
            raise ContrasenaInvalidaError(
                "Contraseña inválida (" + "; ".join(errores) + ")."
            )

        return True


# ==========================================================================
# CLASE COFRE
# ==========================================================================

class Cofre:
    """Representa los cofres que se abren según la calidad de la
    contraseña generada."""

    TIPOS = {
        "Común":      {"puntos": 10},
        "Raro":       {"puntos": 25},
        "Legendario": {"puntos": 50},
        "Maldito":    {"puntos": -20},
    }

    def __init__(self, tipo: str):
        if tipo not in self.TIPOS:
            raise ValueError(f"Tipo de cofre desconocido: {tipo}")
        self.tipo = tipo
        self.puntos = self.TIPOS[tipo]["puntos"]

    @classmethod
    def cofre_para_contrasena_valida(cls) -> "Cofre":
        """Elige aleatoriamente un cofre positivo, con distinta
        probabilidad según su rareza."""
        tipo = random.choices(
            population=["Común", "Raro", "Legendario"],
            weights=[55, 32, 13],
            k=1
        )[0]
        return cls(tipo)

    @classmethod
    def cofre_maldito(cls) -> "Cofre":
        return cls("Maldito")

    def __str__(self):
        signo = "+" if self.puntos >= 0 else ""
        return f"Cofre {self.tipo} ({signo}{self.puntos} pts)"


# ==========================================================================
# CLASE JUEGOCAZADOR
# ==========================================================================

class Cazador:
    """Administra el puntaje, controla el flujo del juego y maneja
    las excepciones a lo largo de varias rondas."""

    def __init__(self, nombre_jugador: str = "Jugador"):
        self.nombre_jugador = nombre_jugador
        self.puntaje = 0
        self.ronda = 0

    def pedir_longitud(self) -> int:
        """Solicita la longitud al usuario, gestionando entradas no
        numéricas y longitudes inválidas mediante excepciones
        personalizadas, hasta obtener un valor correcto."""
        while True:
            entrada = input(
                "\nIngresa la longitud de la contraseña (mínimo 8), "
                "o 'salir' para terminar: "
            ).strip()

            if entrada.lower() in ("salir", "exit", "q"):
                return -1

            try:
                if not entrada.lstrip("-").isdigit():
                    raise EntradaNoNumericaError(
                        f"'{entrada}' no es un número entero válido."
                    )
                longitud = int(entrada)

                if longitud < 8:
                    raise LongitudInvalidaError(
                        "La longitud debe ser de al menos 8 caracteres."
                    )

                return longitud

            except EntradaNoNumericaError as e:
                print(f"Error de entrada: {e}")
            except LongitudInvalidaError as e:
                print(f"Error de longitud: {e}")

    def jugar_ronda(self) -> bool:
        """Ejecuta una ronda completa del juego.
        Devuelve False si el usuario decide salir, True en otro caso."""

        self.ronda += 1
        print(f"\n{'=' * 60}")
        print(f" RONDA {self.ronda}")
        print(f"{'=' * 60}")

        longitud = self.pedir_longitud()
        if longitud == -1:
            return False

        try:
            contrasena = Contrasena(longitud)
        except LongitudInvalidaError as e:
            print(f"Error de longitud: {e}")
            return True

        valor_generado = contrasena.generar()
        print(f"\nContraseña generada: {valor_generado}")

        try:
            contrasena.validar()
            print("¡Contraseña válida! El cofre se abre...")
            cofre = Cofre.cofre_para_contrasena_valida()

        except ContrasenaInvalidaError as e:
            print(f"{e}")
            print("La contraseña activó un cofre maldito...")
            cofre = Cofre.cofre_maldito()

        self.puntaje += cofre.puntos
        print(str(cofre))
        print(f"Puntaje acumulado: {self.puntaje} pts")

        return True

    def continuar(self) -> bool:
        while True:
            respuesta = input(
                "\n¿Deseas continuar jugando? (s/n): "
            ).strip().lower()
            if respuesta in ("s", "si", "sí", "y", "yes"):
                return True
            if respuesta in ("n", "no"):
                return False
            print("Por favor responde 's' para sí o 'n' para no.")

    def iniciar(self):
        print("=" * 60)
        print(" BIENVENIDO AL CAZADOR DE CONTRASEÑAS")
        print("=" * 60)
        print(
            "Genera contraseñas aleatorias para abrir cofres.\n"
            "Cada contraseña válida te dará puntos; una contraseña\n"
            "inválida abrirá un cofre maldito que resta puntos."
        )

        jugando = True
        while jugando:
            jugando = self.jugar_ronda()
            if jugando:
                jugando = self.continuar()

        print("\n" + "=" * 60)
        print(" FIN DEL JUEGO")
        print(f" Jugador: {self.nombre_jugador}")
        print(f" Rondas jugadas: {self.ronda}")
        print(f" Puntaje final: {self.puntaje} pts")
        print("=" * 60)


# ==========================================================================
# PUNTO DE ENTRADA
# ==========================================================================

def main():
    try:
        nombre = input("Ingresa tu nombre de cazador: ").strip() or "Jugador"
        juego = Cazador(nombre)
        juego.iniciar()
    except KeyboardInterrupt:
        print("\n\nJuego interrumpido por el usuario. ¡Hasta la próxima!")
    except ErrorCazadorContrasenas as e:
        print(f"\nError inesperado del juego: {e}")


if __name__ == "__main__":
    main()