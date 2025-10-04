import ply.lex as lex

# Tokens según gramática BNF
tokens = (
    'LETRA',
    'VOCAL',
    'CONSONANTE',
    'DIGIT',
    'SEXO',
    'ENTIDAD',
    'ALNUM',
)

# Estados de México (completo según BNF)
estados = r'(AS|BC|BS|CC|CL|CM|CS|CH|DF|DG|GT|GR|HG|JC|MC|MN|MS|NT|NL|OC|PL|QT|QR|SP|SL|SR|TC|TL|TS|VZ|YN|ZS|NE)'

# Reglas de tokens - orden importa
def t_ENTIDAD(t):
    r'AS|BC|BS|CC|CL|CM|CS|CH|DF|DG|GT|GR|HG|JC|MC|MN|MS|NT|NL|OC|PL|QT|QR|SP|SL|SR|TC|TL|TS|VZ|YN|ZS|NE'
    return t

def t_SEXO(t):
    r'[HMX]'
    return t

def t_VOCAL(t):
    r'[AEIOU]'
    return t

def t_CONSONANTE(t):
    r'[B-DF-HJ-NP-TV-ZÑ]'
    return t

def t_LETRA(t):
    r'[A-ZÑ]'
    return t

def t_DIGIT(t):
    r'[0-9]'
    t.value = int(t.value)
    return t

# Ignorar espacios y tabs
t_ignore = ' \t\n\r'

# Manejo de errores
def t_error(t):
    print(f"Carácter ilegal: '{t.value[0]}' (posición {t.lexpos})")
    t.lexer.skip(1)

# Construcción del lexer
lexer = lex.lex()

# Función para tokenizar CURP con análisis detallado
def tokenize_curp(curp):
    """
    Tokeniza una CURP según la gramática BNF:
    CURP ::= PRIMER4 DATE SEX ENT CONSON3 HOMO2
    """
    lexer.input(curp.upper())
    tokens_list = []
    
    while True:
        tok = lexer.token()
        if not tok:
            break
        tokens_list.append({
            'type': tok.type,
            'value': tok.value,
            'position': tok.lexpos
        })
    
    return tokens_list

def analizar_estructura_curp(curp):
    """
    Analiza la estructura de la CURP según BNF y retorna análisis detallado
    """
    curp = curp.upper().strip()
    
    if len(curp) != 18:
        return {
            'valido': False,
            'error': f'Longitud incorrecta: {len(curp)} (debe ser 18)',
            'estructura': None
        }
    
    try:
        estructura = {
            'primer4': {
                'valor': curp[0:4],
                'componentes': {
                    'primera_letra_ap_paterno': curp[0],
                    'vocal_interna_ap_paterno': curp[1],
                    'primera_letra_ap_materno': curp[2],
                    'primera_letra_nombre': curp[3]
                }
            },
            'fecha': {
                'valor': curp[4:10],
                'año': curp[4:6],
                'mes': curp[6:8],
                'dia': curp[8:10]
            },
            'sexo': {
                'valor': curp[10],
                'descripcion': {
                    'H': 'Hombre',
                    'M': 'Mujer',
                    'X': 'No binario'
                }.get(curp[10], 'Desconocido')
            },
            'entidad': {
                'valor': curp[11:13]
            },
            'consonantes': {
                'valor': curp[13:16],
                'componentes': {
                    'consonante_ap_paterno': curp[13],
                    'consonante_ap_materno': curp[14],
                    'consonante_nombre': curp[15]
                }
            },
            'homoclave': {
                'valor': curp[16:18],
                'homoclave_letra': curp[16],
                'digito_verificador': curp[17]
            }
        }
        
        return {
            'valido': True,
            'estructura': estructura,
            'tokens': tokenize_curp(curp)
        }
        
    except Exception as e:
        return {
            'valido': False,
            'error': str(e),
            'estructura': None
        }

# Validación BNF completa
def validar_bnf_curp(curp):
    """
    Valida CURP contra gramática BNF completa:
    CURP      ::= PRIMER4 DATE SEX ENT CONSON3 HOMO2
    PRIMER4   ::= LETRA VOCAL LETRA LETRA
    DATE      ::= DIGIT{2} MONTH DAY
    MONTH     ::= "01".."12"
    DAY       ::= "01".."31"
    SEX       ::= "H" | "M" | "X"
    ENT       ::= estados válidos
    CONSON3   ::= CONSONANTE{3}
    HOMO2     ::= ALNUM{2}
    """
    import re
    
    patron = r'^[A-ZÑ]{1}[AEIOU]{1}[A-ZÑ]{2}\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])[HMX](AS|BC|BS|CC|CL|CM|CS|CH|DF|DG|GT|GR|HG|JC|MC|MN|MS|NT|NL|OC|PL|QT|QR|SP|SL|SR|TC|TL|TS|VZ|YN|ZS|NE)[B-DF-HJ-NP-TV-ZÑ]{3}[A-Z0-9]{2}$'
    
    return re.match(patron, curp.upper()) is not None