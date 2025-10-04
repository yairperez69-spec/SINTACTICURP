import re
import unicodedata
from datetime import datetime

class CURPParser:
    def __init__(self):
        # Catálogo oficial de estados
        self.estados = {
            'AS': 'Aguascalientes', 'BC': 'Baja California', 'BS': 'Baja California Sur',
            'CC': 'Campeche', 'CL': 'Coahuila', 'CM': 'Colima', 'CS': 'Chiapas',
            'CH': 'Chihuahua', 'DF': 'Ciudad de México', 'DG': 'Durango',
            'GT': 'Guanajuato', 'GR': 'Guerrero', 'HG': 'Hidalgo', 'JC': 'Jalisco',
            'MC': 'México', 'MN': 'Michoacán', 'MS': 'Morelos', 'NT': 'Nayarit',
            'NL': 'Nuevo León', 'OC': 'Oaxaca', 'PL': 'Puebla', 'QT': 'Querétaro',
            'QR': 'Quintana Roo', 'SP': 'San Luis Potosí', 'SL': 'Sinaloa',
            'SR': 'Sonora', 'TC': 'Tabasco', 'TS': 'Tamaulipas', 'TL': 'Tlaxcala',
            'VZ': 'Veracruz', 'YN': 'Yucatán', 'ZS': 'Zacatecas', 'NE': 'Nacido en el Extranjero'
        }
        
        self.palabras_inconvenientes = [
            'BACA', 'BAKA', 'BUEI', 'BUEY', 'CACA', 'CACO', 'CAGA', 'CAGO',
            'CAKA', 'CAKO', 'COGE', 'COGI', 'COJA', 'COJE', 'COJI', 'COJO',
            'COLA', 'CULO', 'FALO', 'FETO', 'GETA', 'GUEI', 'GUEY', 'JOTO',
            'KACA', 'KACO', 'KAGA', 'KAGO', 'KAKA', 'KAKO', 'KOGE', 'KOGI',
            'KOJA', 'KOJE', 'KOJI', 'KOJO', 'KOLA', 'KULO', 'LILO', 'LOCA',
            'LOCO', 'LOKA', 'LOKO', 'MAME', 'MAMO', 'MEAR', 'MEAS', 'MEON',
            'MIAR', 'MION', 'MOCO', 'MOKO', 'MULA', 'MULO', 'NACA', 'NACO',
            'PEDA', 'PEDO', 'PENE', 'PIPI', 'PITO', 'POPO', 'PUTA', 'PUTO',
            'QULO', 'RATA', 'ROBA', 'ROBE', 'ROBO', 'RUIN', 'SENO', 'TETA',
            'VACA', 'VAGA', 'VAGO', 'VAKA', 'VUEI', 'VUEY', 'WUEI', 'WUEY'
        ]
        
        # Nombres comunes que se omiten en CURP
        self.nombres_comunes = ['MARIA', 'JOSE', 'MA', 'MA.', 'J', 'J.']
        
        # Patrón BNF estricto de CURP
        self.patron_curp = r'^[A-ZÑ]{4}(?:\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01]))[HMX](?:AS|BC|BS|CC|CL|CM|CS|CH|DF|DG|GT|GR|HG|JC|MC|MN|MS|NT|NL|OC|PL|QT|QR|SP|SL|SR|TC|TL|TS|VZ|YN|ZS|NE)[B-DF-HJ-NP-TV-Z]{3}[A-Z0-9]{2}$'
        
        # Tabla de valores para cálculo de homoclave
        self.tabla_homoclave = "0123456789ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"

    def normalizar(self, texto):
        """Normaliza el texto: elimina acentos, convierte a mayúsculas"""
        if not texto:
            return ""
        # Eliminar acentos
        texto = ''.join(
            c for c in unicodedata.normalize('NFD', texto)
            if unicodedata.category(c) != 'Mn'
        )
        # Convertir a mayúsculas y eliminar caracteres no alfabéticos excepto espacios
        texto = texto.upper()
        texto = re.sub(r'[^A-ZÑ\s]', '', texto)
        return texto.strip()

    def elegir_nombre_principal(self, nombres):
        """Elige el nombre principal omitiendo nombres comunes como MARIA o JOSE"""
        if not nombres:
            return ""
        
        palabras = nombres.strip().split()
        if len(palabras) == 0:
            return ""
        
        # Si solo hay un nombre, usarlo
        if len(palabras) == 1:
            return palabras[0]
        
        # Si el primer nombre es MARIA o JOSE, usar el segundo
        if palabras[0] in self.nombres_comunes and len(palabras) > 1:
            return palabras[1]
        
        return palabras[0]

    def primera_vocal_interna(self, palabra):
        """Obtiene la primera vocal interna (después de la primera letra)"""
        if len(palabra) < 2:
            return 'X'
        
        for char in palabra[1:]:
            if char in 'AEIOU':
                return char
        return 'X'

    def primera_consonante_interna(self, palabra):
        """Obtiene la primera consonante interna (después de la primera letra)"""
        if len(palabra) < 2:
            return 'X'
        
        consonantes = 'BCDFGHJKLMNÑPQRSTVWXYZ'
        for char in palabra[1:]:
            if char in consonantes:
                return char
        return 'X'

    def calcular_digito_verificador(self, curp_parcial):
        """Calcula el dígito verificador de la CURP (últimos 2 caracteres)"""
        # Tabla de equivalencias
        suma = 0
        for i, char in enumerate(curp_parcial):
            if char.isdigit():
                valor = int(char)
            else:
                valor = self.tabla_homoclave.index(char)
            suma += valor * (18 - i)
        
        residuo = suma % 10
        digito = (10 - residuo) % 10
        
        # Homoclave simplificada (en producción se consulta con RENAPO)
        homoclave = str(digito)
        return homoclave + str(digito)

    def validar_estructura(self, curp):
        """Valida la estructura según gramática BNF"""
        if len(curp) != 18:
            return False, "La CURP debe tener exactamente 18 caracteres"
        
        if not re.match(self.patron_curp, curp.upper()):
            return False, "Formato de CURP inválido según gramática BNF"
        
        return True, "Estructura válida según gramática BNF"

    def validar_fecha(self, curp):
        """Valida la fecha de nacimiento en la CURP"""
        try:
            año = curp[4:6]
            mes = curp[6:8]
            dia = curp[8:10]
            
            año_actual = datetime.now().year % 100
            if int(año) <= año_actual:
                año_completo = f"20{año}"
            else:
                año_completo = f"19{año}"
            
            fecha = datetime.strptime(f"{año_completo}{mes}{dia}", "%Y%m%d")
            
            if fecha > datetime.now():
                return False, "La fecha de nacimiento no puede ser futura"
            
            return True, f"Fecha válida: {fecha.strftime('%d/%m/%Y')}"
        except ValueError:
            return False, "Fecha de nacimiento inválida"

    def validar_sexo(self, curp):
        """Valida el sexo en la CURP (H, M, X)"""
        sexo = curp[10]
        if sexo in ['H', 'M', 'X']:
            sexo_map = {'H': 'Hombre', 'M': 'Mujer', 'X': 'No binario'}
            return True, f"Sexo: {sexo_map[sexo]}"
        return False, "Sexo inválido (debe ser H, M o X)"

    def validar_estado(self, curp):
        """Valida el código del estado"""
        estado = curp[11:13]
        if estado in self.estados:
            return True, f"Estado: {self.estados[estado]}"
        return False, f"Código de estado inválido: {estado}"

    def validar_consonantes(self, curp):
        """Valida que las consonantes internas sean válidas"""
        consonantes = curp[13:16]
        consonantes_validas = 'BCDFGHJKLMNÑPQRSTVWXYZ'
        
        for char in consonantes:
            if char not in consonantes_validas:
                return False, f"Consonante inválida en posición de consonantes internas: {char}"
        
        return True, "Consonantes internas válidas"

    def detectar_palabras_inconvenientes(self, curp):
        """Detecta si las primeras 4 letras forman una palabra inconveniente"""
        primeras_letras = curp[0:4]
        if primeras_letras in self.palabras_inconvenientes:
            return True, f"Advertencia: Contiene palabra altisonante ({primeras_letras})"
        return False, "Sin palabras inconvenientes"

    def validar_datos_semanticos(self, datos):
        """Validación semántica de los datos de entrada"""
        errores = []
        
        ap_paterno = datos.get('apellido_paterno', '').strip()
        if not ap_paterno or len(ap_paterno) < 2:
            errores.append("El apellido paterno debe tener al menos 2 caracteres")
        elif not re.match(r'^[A-ZÑa-zñ\sáéíóúÁÉÍÓÚ]+$', ap_paterno):
            errores.append("El apellido paterno solo puede contener letras")
        
        ap_materno = datos.get('apellido_materno', '').strip()
        if not ap_materno or len(ap_materno) < 2:
            errores.append("El apellido materno debe tener al menos 2 caracteres")
        elif not re.match(r'^[A-ZÑa-zñ\sáéíóúÁÉÍÓÚ]+$', ap_materno):
            errores.append("El apellido materno solo puede contener letras")
        
        nombre = datos.get('nombre', '').strip()
        if not nombre or len(nombre) < 2:
            errores.append("El nombre debe tener al menos 2 caracteres")
        elif not re.match(r'^[A-ZÑa-zñ\sáéíóúÁÉÍÓÚ]+$', nombre):
            errores.append("El nombre solo puede contener letras")
        
        try:
            fecha_str = datos.get('fecha_nacimiento', '')
            fecha = datetime.strptime(fecha_str, '%d/%m/%Y')
            
            if fecha > datetime.now():
                errores.append("La fecha de nacimiento no puede ser futura")
            
            if fecha.year < 1900:
                errores.append("La fecha de nacimiento no puede ser anterior a 1900")
            
            año_actual = datetime.now().year
            edad = año_actual - fecha.year
            if edad > 120:
                errores.append("La edad calculada no es válida (mayor a 120 años)")
            
        except ValueError:
            errores.append("Formato de fecha inválido. Use DD/MM/YYYY")
        
        sexo = datos.get('sexo', '').upper()
        if sexo not in ['H', 'M', 'X']:
            errores.append("El sexo debe ser 'H', 'M' o 'X'")
        
        estado = datos.get('estado', '').upper()
        if estado not in self.estados:
            errores.append(f"El código de estado '{estado}' no es válido")
        
        return errores

    def analizar_curp(self, curp):
        """Análisis completo de la CURP"""
        curp = curp.upper().strip()
        
        resultado = {
            'curp': curp,
            'valida': True,
            'detalles': [],
            'errores': []
        }
        
        valido, mensaje = self.validar_estructura(curp)
        if not valido:
            resultado['valida'] = False
            resultado['errores'].append(mensaje)
            return resultado
        resultado['detalles'].append(mensaje)
        
        valido, mensaje = self.validar_fecha(curp)
        if not valido:
            resultado['valida'] = False
            resultado['errores'].append(mensaje)
        else:
            resultado['detalles'].append(mensaje)
        
        valido, mensaje = self.validar_sexo(curp)
        if not valido:
            resultado['valida'] = False
            resultado['errores'].append(mensaje)
        else:
            resultado['detalles'].append(mensaje)
        
        valido, mensaje = self.validar_estado(curp)
        if not valido:
            resultado['valida'] = False
            resultado['errores'].append(mensaje)
        else:
            resultado['detalles'].append(mensaje)
        
        valido, mensaje = self.validar_consonantes(curp)
        if not valido:
            resultado['valida'] = False
            resultado['errores'].append(mensaje)
        else:
            resultado['detalles'].append(mensaje)
        
        tiene_palabra, mensaje = self.detectar_palabras_inconvenientes(curp)
        if tiene_palabra:
            resultado['detalles'].append(mensaje)
        
        if resultado['valida']:
            resultado['info'] = {
                'apellido_paterno_inicial': curp[0:2],
                'apellido_materno_inicial': curp[2],
                'nombre_inicial': curp[3],
                'fecha_nacimiento': f"{curp[8:10]}/{curp[6:8]}/{curp[4:6]}",
                'sexo': 'Hombre' if curp[10] == 'H' else ('Mujer' if curp[10] == 'M' else 'No binario'),
                'estado': self.estados.get(curp[11:13], 'Desconocido'),
                'consonantes_internas': curp[13:16],
                'homoclave': curp[16:18]
            }
        
        return resultado

    def generar_curp(self, datos):
        """Genera una CURP según el algoritmo oficial"""
        errores = self.validar_datos_semanticos(datos)
        if errores:
            raise ValueError(f"Errores de validación semántica: {' | '.join(errores)}")
        
        try:
            # Normalizar datos
            ap_paterno = self.normalizar(datos['apellido_paterno'])
            ap_materno = self.normalizar(datos['apellido_materno'])
            nombre_completo = self.normalizar(datos['nombre'])
            nombre_principal = self.elegir_nombre_principal(nombre_completo)
            
            # Bloque 1: PRIMER4 (4 letras iniciales)
            letra1 = ap_paterno[0]
            vocal = self.primera_vocal_interna(ap_paterno)
            letra3 = ap_materno[0] if ap_materno else 'X'
            letra4 = nombre_principal[0] if nombre_principal else 'X'
            
            primer4 = letra1 + vocal + letra3 + letra4
            
            # Verificar palabras inconvenientes
            if primer4 in self.palabras_inconvenientes:
                primer4 = primer4[0:3] + 'X'
            
            # Bloque 2: DATE (AAMMDD)
            fecha = datetime.strptime(datos['fecha_nacimiento'], '%d/%m/%Y')
            año = fecha.strftime('%y')
            mes = fecha.strftime('%m')
            dia = fecha.strftime('%d')
            date = año + mes + dia
            
            # Bloque 3: SEX (H, M, X)
            sexo = datos['sexo'].upper()
            
            # Bloque 4: ENT (Estado)
            entidad = datos['estado'].upper()
            
            # Bloque 5: CONSON3 (3 consonantes internas)
            cons1 = self.primera_consonante_interna(ap_paterno)
            cons2 = self.primera_consonante_interna(ap_materno) if ap_materno else 'X'
            cons3 = self.primera_consonante_interna(nombre_principal) if nombre_principal else 'X'
            conson3 = cons1 + cons2 + cons3
            
            # Construir CURP parcial
            curp_parcial = primer4 + date + sexo + entidad + conson3
            
            # Bloque 6: HOMO2 (Homoclave + dígito verificador)
            homo2 = self.calcular_digito_verificador(curp_parcial)
            
            curp_completa = curp_parcial + homo2
            
            return curp_completa
            
        except Exception as e:
            raise ValueError(f"Error al generar CURP: {str(e)}")