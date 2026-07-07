# ===================================================
# Nombre del estudiante: Diana Sofia Rodriguez
# Grupo: 213023A_2202
# Programa: Ingenieria de Sistemas
# Código Fuente: autoría propia
# ===================================================
# prueba commit 2

import datetime
import logging
from abc import ABC, abstractmethod

# ==========================================
# CONSTANTES Y CONFIGURACIÓN DE LOGS
# ==========================================
LOG_FILE = "software_fj_errors.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# ==========================================
# EXCEPCIONES PERSONALIZADAS
# ==========================================
class SoftwareFJException(Exception):
    """Excepción base para el sistema Software FJ."""
    def __init__(self, mensaje, causa=None):
        super().__init__(mensaje)
        if causa:
            self.__cause__ = causa

class ValidacionDatosError(SoftwareFJException):
    """Se lanza cuando los datos de entrada no cumplen las reglas de negocio."""
    pass

class OperacionNoPermitidaError(SoftwareFJException):
    """Se lanza cuando se intenta realizar una acción inválida sobre un objeto (ej. cancelar reserva ya cancelada)."""
    pass

class ReservaInvalidaError(SoftwareFJException):
    """Se lanza cuando el proceso de reserva falla por inconsistencias o falta de disponibilidad."""
    pass

# ==========================================
# CLASES ABSTRACTAS Y DE ENTIDAD
# ==========================================
class EntidadSistema(ABC):
    """Clase abstracta que representa cualquier entidad con un ID único en el sistema."""
    def __init__(self, id_entidad: str):
        self._id_entidad = id_entidad

    @property
    def id_entidad(self) -> str:
        return self._id_entidad

    @abstractmethod
    def obtener_detalles(self) -> str:
        """Devuelve una cadena con la información detallada de la entidad."""
        pass


class Cliente(EntidadSistema):
    """Representa a un cliente del sistema con encapsulación estricta."""
    def __init__(self, id_cliente: str, nombre: str, email: str):
        super().__init__(id_cliente)
        self.nombre = nombre
        self.email = email

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str):
        if not valor or not valor.strip():
            raise ValidacionDatosError("El nombre del cliente no puede estar vacío.")
        self._nombre = valor.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, valor: str):
        if not valor or "@" not in valor:
            raise ValidacionDatosError(f"El correo electrónico '{valor}' no es válido.")
        self._email = valor.strip()

    def obtener_detalles(self) -> str:
        return f"Cliente ID: {self.id_entidad} | Nombre: {self.nombre} | Email: {self.email}"


# ==========================================
# JERARQUÍA DE SERVICIOS (POLIMORFISMO)
# ==========================================
class Servicio(EntidadSistema, ABC):
    """Clase abstracta que define la estructura base de un servicio de Software FJ."""
    def __init__(self, id_servicio: str, nombre_servicio: str, costo_base: float):
        super().__init__(id_servicio)
        self._nombre_servicio = nombre_servicio
        self.costo_base = costo_base

    @property
    def nombre_servicio(self) -> str:
        return self._nombre_servicio

    @property
    def costo_base(self) -> float:
        return self._costo_base

    @costo_base.setter
    def costo_base(self, valor: float):
        if valor < 0:
            raise ValidacionDatosError("El costo base no puede ser un valor negativo.")
        self._costo_base = valor

    @abstractmethod
    def calcular_costo_total(self, duracion: int, **kwargs) -> float:
        """Calcula el costo en función de la duración (horas/días) y parámetros extra."""
        pass

    @abstractmethod
    def validar_parametros_reserva(self, duracion: int, **kwargs):
        """Valida si los parámetros son aptos para efectuar una reserva."""
        pass


class ReservaSala(Servicio):
    """Servicio de reserva de salas de juntas o capacitación."""
    def __init__(self, id_servicio: str, nombre_servicio: str, costo_base: float, capacidad_max: int):
        super().__init__(id_servicio, nombre_servicio, costo_base)
        if capacidad_max <= 0:
            raise ValidacionDatosError("La capacidad máxima de la sala debe ser mayor a cero.")
        self._capacidad_max = capacidad_max

    def validar_parametros_reserva(self, duracion: int, **kwargs):
        # La duración se evalúa en horas
        if duracion <= 0 or duracion > 12:
            raise ReservaInvalidaError("La reserva de salas debe ser entre 1 y 12 horas.")
        
        asistentes = kwargs.get("asistentes", 0)
        if asistentes <= 0:
            raise ReservaInvalidaError("Debe especificar un número de asistentes mayor a cero.")
        if asistentes > self._capacidad_max:
            raise ReservaInvalidaError(f"El número de asistentes ({asistentes}) excede la capacidad de la sala ({self._capacidad_max}).")

    def calcular_costo_total(self, duracion: int, **kwargs) -> float:
        """
        Sobrecarga Simulada:
        Si se pasa un 'descuento_corporativo' (float), se aplica directamente.
        """
        self.validar_parametros_reserva(duracion, **kwargs)
        costo = self.costo_base * duracion
        
        descuento = kwargs.get("descuento_corporativo", 0.0)
        if descuento > 0:
            costo -= (costo * descuento)
        return costo

    def obtener_detalles(self) -> str:
        return f"Sala ID: {self.id_entidad} | {self.nombre_servicio} | Capacidad: {self._capacidad_max} | Costo/Hora: ${self.costo_base:.2f}"


class AlquilerEquipos(Servicio):
    """Servicio de alquiler de laptops, servidores de prueba o proyectores."""
    def __init__(self, id_servicio: str, nombre_servicio: str, costo_base: float, stock_disponible: int):
        super().__init__(id_servicio, nombre_servicio, costo_base)
        self.stock_disponible = stock_disponible

    @property
    def stock_disponible(self) -> int:
        return self._stock_disponible

    @stock_disponible.setter
    def stock_disponible(self, valor: int):
        if valor < 0:
            raise ValidacionDatosError("El stock de equipos no puede ser negativo.")
        self._stock_disponible = valor

    def validar_parametros_reserva(self, duracion: int, **kwargs):
        # La duración se evalúa en días
        if duracion <= 0:
            raise ReservaInvalidaError("La duración del alquiler debe ser de al menos 1 día.")
        
        cantidad = kwargs.get("cantidad_equipos", 0)
        if cantidad <= 0:
            raise ReservaInvalidaError("Debe solicitar al menos 1 equipo para el alquiler.")
        if cantidad > self.stock_disponible:
            raise ReservaInvalidaError(f"No hay suficiente stock. Solicitados: {cantidad}, Disponibles: {self.stock_disponible}")

    def calcular_costo_total(self, duracion: int, **kwargs) -> float:
        """
        Sobrecarga Simulada:
        Calcula el costo base por días y cantidad. Si incluye 'seguro', añade un recargo fijo.
        """
        self.validar_parametros_reserva(duracion, **kwargs)
        cantidad = kwargs.get("cantidad_equipos")
        costo = (self.costo_base * cantidad) * duracion
        
        if kwargs.get("incluye_seguro", False):
            costo += 15.0 * cantidad  # Recargo fijo de seguro por equipo
        return costo

    def obtener_detalles(self) -> str:
        return f"Equipo ID: {self.id_entidad} | {self.nombre_servicio} | Stock: {self.stock_disponible} | Costo/Día: ${self.costo_base:.2f}"


class AsesoriaEspecializada(Servicio):
    """Servicio de consultoría en infraestructura, desarrollo o ciberseguridad."""
    def __init__(self, id_servicio: str, nombre_servicio: str, costo_base: float, especialista: str):
        super().__init__(id_servicio, nombre_servicio, costo_base)
        self.especialista = especialista

    def validar_parametros_reserva(self, duracion: int, **kwargs):
        # Duración en horas
        if duracion <= 0:
            raise ReservaInvalidaError("La asesoría debe durar al menos 1 hora.")

    def calcular_costo_total(self, duracion: int, **kwargs) -> float:
        """
        Sobrecarga Simulada:
        Aplica un cargo de impuesto ('iva') si se pasa explícitamente, de lo contrario asume 0%.
        """
        self.validar_parametros_reserva(duracion, **kwargs)
        costo = self.costo_base * duracion
        iva = kwargs.get("iva", 0.0)
        return costo * (1 + iva)

    def obtener_detalles(self) -> str:
        return f"Asesoría ID: {self.id_entidad} | {self.nombre_servicio} | Especialista: {self.especialista} | Costo/Hora: ${self.costo_base:.2f}"


# ==========================================
# CLASE RESERVA Y GESTIÓN DE ESTADOS
# ==========================================
class Reserva:
    """Clase mediadora que unifica un Cliente y un Servicio bajo condiciones específicas."""
    def __init__(self, id_reserva: str, cliente: Cliente, servicio: Servicio, duracion: int, **kwargs):
        self._id_reserva = id_reserva
        self._cliente = cliente
        self._servicio = servicio
        self._duracion = duracion
        self._kwargs = kwargs
        self._estado = "PENDIENTE"
        self._costo_calculado = 0.0

    @property
    def id_reserva(self) -> str:
        return self._id_reserva

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def costo_calculado(self) -> float:
        return self._costo_calculado

    def procesar_y_confirmar(self):
        """Aplica el flujo de validación, cálculo de costos y confirmación."""
        try:
            if self._estado != "PENDIENTE":
                raise OperacionNoPermitidaError(f"No se puede confirmar una reserva en estado: {self._estado}")
            
            # Polimorfismo en validación y cálculo
            self._servicio.validar_parametros_reserva(self._duracion, **self._kwargs)
            self._costo_calculado = self._servicio.calcular_costo_total(self._duracion, **self._kwargs)
            
            # Si el servicio es alquiler, descontamos del stock al confirmar
            if isinstance(self._servicio, AlquilerEquipos):
                self._servicio.stock_disponible -= self._kwargs.get("cantidad_equipos", 0)

            self._estado = "CONFIRMADA"
            
        except (ReservaInvalidaError, ValidacionDatosError) as e:
            self._estado = "FALLIDA"
            # Encadenamiento de excepciones constructivo
            raise ReservaInvalidaError(f"Error crítico procesando la Reserva {self._id_reserva}: {str(e)}") from e

    def cancelar_reserva(self):
        """Cancela la reserva y restituye inventarios si aplica."""
        if self._estado == "CANCELADA":
            raise OperacionNoPermitidaError(f"La reserva {self._id_reserva} ya se encuentra cancelada.")
        if self._estado == "FALLIDA":
            raise OperacionNoPermitidaError(f"No se puede cancelar una reserva fallida.")
        
        # Devolución de stock si aplica
        if self._estado == "CONFIRMADA" and isinstance(self._servicio, AlquilerEquipos):
            self._servicio.stock_disponible += self._kwargs.get("cantidad_equipos", 0)
            
        self._estado = "CANCELADA"

    def __str__(self) -> str:
        return f"Reserva [{self._id_reserva}] | Cliente: {self._cliente.nombre} | Servicio: {self._servicio.nombre_servicio} | Estado: {self._estado} | Costo Total: ${self._costo_calculado:.2f}"


# ==========================================
# MOTOR DEL SISTEMA 
# ==========================================
class SistemaSoftwareFJ:
    """Clase principal que actúa como almacén en memoria y fachada operativa."""
    def __init__(self):
        self.clientes = {}
        self.servicios = {}
        self.reservas = {}

    def registrar_cliente(self, id_cliente: str, nombre: str, email: str):
        try:
            if id_cliente in self.clientes:
                raise ValidacionDatosError(f"El ID de cliente '{id_cliente}' ya se encuentra registrado.")
            nuevo_cliente = Cliente(id_cliente, nombre, email)
            self.clientes[id_cliente] = nuevo_cliente
            print(f"[ÉXITO] Cliente registrado correctamente: {nombre}")
        except Exception as e:
            logging.error(f"Error al registrar cliente [{id_cliente}]: {str(e)}")
            raise

    def registrar_servicio(self, servicio: Servicio):
        try:
            if servicio.id_entidad in self.servicios:
                raise ValidacionDatosError(f"El ID de servicio '{servicio.id_entidad}' ya existe.")
            self.servicios[servicio.id_entidad] = servicio
            print(f"[ÉXITO] Servicio registrado correctamente: {servicio.nombre_servicio}")
        except Exception as e:
            logging.error(f"Error al registrar servicio [{servicio.id_entidad}]: {str(e)}")
            raise

    def crear_reserva(self, id_reserva: str, id_cliente: str, id_servicio: str, duracion: int, **kwargs):
        reserva_instancia = None
        try:
            if id_reserva in self.reservas:
                raise OperacionNoPermitidaError(f"El ID de reserva '{id_reserva}' ya está duplicado.")
            
            cliente = self.clientes.get(id_cliente)
            servicio = self.servicios.get(id_servicio)

            if not cliente:
                raise ValidacionDatosError(f"El cliente con ID '{id_cliente}' no existe en la base de datos volátil.")
            if not servicio:
                raise ValidacionDatosError(f"El servicio con ID '{id_servicio}' no existe en el catálogo.")

            reserva_instancia = Reserva(id_reserva, cliente, servicio, duracion, **kwargs)
            self.reservas[id_reserva] = reserva_instancia
            
            # Procesamiento interno bajo reglas estrictas
            reserva_instancia.procesar_y_confirmar()
            print(f"[ÉXITO] Reserva {id_reserva} CONFIRMADA. Total: ${reserva_instancia.costo_calculado:.2f}")

        except Exception as error_origen:
            # Captura transversal, registro en log y re-lanzamiento para manejo en la UI/Simulador
            mensaje_error = f"Fallo en transacción de Reserva [{id_reserva}]: {str(error_origen)}"
            logging.error(mensaje_error)
            raise


# ==========================================
# INTERFAZ DE USUARIO E INYECTOR DE PRUEBAS
# ==========================================
def ejecutar_simulacion_10_operaciones(sistema: SistemaSoftwareFJ):
    """Ejecuta de manera controlada el set de 10 pruebas requeridas."""
    print("\n" + "="*60)
    print(" INICIANDO SIMULACIÓN DE 10 OPERACIONES REQUERIDAS")
    print("="*60)

    # 1. Registro de Cliente Válido
    print("\n--- Operación 1: Registro de cliente válido ---")
    try:
        sistema.registrar_cliente("C001", "Luis Barbosa", "luis@empresa.com")
    except Exception: pass

    # 2. Registro de Cliente Inválido (Email sin arroba)
    print("\n--- Operación 2: Registro de cliente inválido (Email erróneo) ---")
    try:
        sistema.registrar_cliente("C002", "Carlos Pérez", "carlosperez.com")
    except Exception as e:
        print(f"[MANEJO DE EXCEPCIÓN] Bloqueado con éxito: {e}")

    # 3. Registro de Servicio Válido (Sala)
    print("\n--- Operación 3: Registro de servicio válido (Sala) ---")
    try:
        sala = ReservaSala("S001", "Sala de Juntas Ejecutiva", costo_base=50.0, capacidad_max=10)
        sistema.registrar_servicio(sala)
    except Exception: pass

    # 4. Registro de Servicio Inválido (Costo negativo)
    print("\n--- Operación 4: Registro de servicio inválido (Costo negativo) ---")
    try:
        servicio_error = AlquilerEquipos("S002", "Laptops Dev", costo_base=-10.0, stock_disponible=5)
        sistema.registrar_servicio(servicio_error)
    except Exception as e:
        print(f"[MANEJO DE EXCEPCIÓN] Bloqueado con éxito: {e}")

    # Inicializar servicios adicionales correctos para habilitar flujos posteriores
    try:
        sistema.registrar_servicio(AlquilerEquipos("S002", "Laptops Core i9", costo_base=25.0, stock_disponible=5))
        sistema.registrar_servicio(AsesoriaEspecializada("S003", "Consultoría DevSecOps", costo_base=120.0, especialista ="Ing. Vargas"))
    except Exception: pass

    # 5. Reserva Exitosa de Sala (Uso de sobrecarga simulada: descuento_corporativo)
    print("\n--- Operación 5: Reserva exitosa de sala (Con descuento corporativo) ---")
    try:
        sistema.crear_reserva("R001", "C001", "S001", duracion=4, asistentes=6, descuento_corporativo=0.10)
    except Exception: pass

    # 6. Reserva Fallida de Sala (Exceso de asistentes)
    print("\n--- Operación 6: Reserva fallida de sala (Capacidad superada) ---")
    try:
        sistema.crear_reserva("R002", "C001", "S001", duracion=2, asistentes=15)
    except Exception as e:
        print(f"[MANEJO DE EXCEPCIÓN] Bloqueado con éxito: {e}")

    # 7. Reserva Exitosa de Alquiler de Equipos (Uso de sobrecarga: incluye_seguro)
    print("\n--- Operación 7: Reserva exitosa de equipos (Con cobro de seguro) ---")
    try:
        sistema.crear_reserva("R003", "C001", "S002", duracion=5, cantidad_equipos=3, incluye_seguro=True)
    except Exception: pass

    # 8. Reserva Fallida de Alquiler de Equipos (Stock Insuficiente)
    print("\n--- Operación 8: Reserva fallida de equipos (Stock insuficiente) ---")
    try:
        # Quedaban 2 en stock, se piden 4
        sistema.crear_reserva("R004", "C001", "S002", duracion=2, cantidad_equipos=4)
    except Exception as e:
        print(f"[MANEJO DE EXCEPCIÓN] Bloqueado con éxito: {e}")

    # 9. Reserva Exitosa de Asesoría (Uso de sobrecarga: IVA)
    print("\n--- Operación 9: Reserva exitosa de asesoría especializada (Con IVA) ---")
    try:
        sistema.crear_reserva("R005", "C001", "S003", duracion=3, iva=0.19)
    except Exception: pass

    # 10. Operación No Permitida (Cancelar una reserva no existente o doble cancelación)
    print("\n--- Operación 10: Intento de cancelación inválida ---")
    try:
        reserva = sistema.reservas.get("R001")
        if reserva:
            reserva.cancelar_reserva()
            print("[INFO] Reserva R001 cancelada correctamente la primera vez.")
            # Intento duplicado para forzar excepción
            reserva.cancelar_reserva()
    except Exception as e:
        print(f"[MANEJO DE EXCEPCIÓN] Bloqueado con éxito: {e}")

    print("\n" + "="*60)
    print(" FIN DE LA SIMULACIÓN CONTROLADA. EL SISTEMA SIGUE EN EJECUCIÓN.")
    print("="*60 + "\n")


def mostrar_menu_interactivo():
    sistema = SistemaSoftwareFJ()
    
    # Pre-ejecutar la simulación requerida de 10 pasos
    ejecutar_simulacion_10_operaciones(sistema)
    
    while True:
        print("--- PANEL DE CONTROL INTERACTIVO - SOFTWARE FJ ---")
        print("1. Registrar nuevo Cliente")
        print("2. Ver Catálogo de Servicios")
        print("3. Crear una Reserva")
        print("4. Listar todas las Reservas")
        print("5. Ver archivo de logs de errores")
        print("6. Salir")
        
        opcion = input("Seleccione una opción: ").strip()
        
        # Demostración del uso exhaustivo de bloques try/except/else/finally
        try:
            if opcion == "1":
                id_c = input("ID Cliente: ")
                nom = input("Nombre: ")
                cor = input("Email: ")
                sistema.registrar_cliente(id_c, nom, cor)
                
            elif opcion == "2":
                print("\n--- SERVICIOS DISPONIBLES ---")
                if not sistema.servicios:
                    print("No hay servicios en el catálogo.")
                for s in sistema.servicios.values():
                    print(s.obtener_detalles())
                print()
                
            elif opcion == "3":
                id_r = input("ID Reserva Único: ")
                id_c = input("ID Cliente: ")
                id_s = input("ID Servicio: ")
                dur = int(input("Duración (Horas para Sala/Asesoría, Días para Equipos): "))
                
                # Menú dinámico de parámetros según tipo de servicio escogido
                serv = sistema.servicios.get(id_s)
                parametros_extra = {}
                if isinstance(serv, ReservaSala):
                    parametros_extra['asistentes'] = int(input("Cantidad de asistentes: "))
                    desc = input("¿Aplica descuento corporativo? (0.0 a 1.0, Enter para 0): ")
                    parametros_extra['descuento_corporativo'] = float(desc) if desc else 0.0
                elif isinstance(serv, AlquilerEquipos):
                    parametros_extra['cantidad_equipos'] = int(input("Cantidad de equipos a retirar: "))
                    seg = input("¿Desea adquirir seguro contra todo riesgo? (s/n): ")
                    parametros_extra['incluye_seguro'] = True if seg.lower() == 's' else False
                elif isinstance(serv, AsesoriaEspecializada):
                    tax = input("Introduzca tasa impositiva IVA (ej. 0.19 para 19%, Enter para 0): ")
                    parametros_extra['iva'] = float(tax) if tax else 0.0
                
                sistema.crear_reserva(id_r, id_c, id_s, dur, **parametros_extra)
                
            elif opcion == "4":
                print("\n--- HISTORIAL DE RESERVAS REGISTRADAS ---")
                if not sistema.reservas:
                    print("No se registran reservas en la sesión.")
                for r in sistema.reservas.values():
                    print(r)
                print()
                
            elif opcion == "5":
                print(f"\n--- ÚLTIMAS LÍNEAS DEL ARCHIVO DE LOGS ({LOG_FILE}) ---")
                try:
                    with open(LOG_FILE, "r") as archivo_log:
                        lineas = archivo_log.readlines()
                        for linea in lineas[-15:]:  # Mostrar los últimos 15 eventos
                            print(linea.strip())
                except FileNotFoundError:
                    print("El archivo de logs aún no ha sido creado. No se han producido excepciones.")
                print()
                
            elif opcion == "6":
                print("Finalizando ejecución del sistema Software FJ. ¡Buen día!")
                break
            else:
                print("[ADVERTENCIA] Opción inválida.")
                
        except ValueError as err_tipo:
            print(f"\n[ERROR DE ENTRADA]: Se esperaba un valor numérico válido. Detalles: {err_tipo}")
            logging.error(f"Entrada de datos inválida en el menú interactivo: {str(err_tipo)}")
        except Exception as e:
            # Captura genérica de burbujeo de excepciones de negocio no capturadas abajo
            print(f"\n[ERROR OPERATIVO COARTADO]: {e}")
        else:
            # Demostración del bloque ELSE: Se ejecuta sólo si el bloque TRY no levantó excepciones
            print("\n[SISTEMA]: Operación completada en la interfaz sin interrupciones críticas.")
        finally:
            # Demostración del bloque FINALLY: Se ejecuta SIEMPRE
            print("-" * 50)


if __name__ == "__main__":
    mostrar_menu_interactivo()