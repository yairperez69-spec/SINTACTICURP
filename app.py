from flask import Flask, render_template, request, jsonify
from curp_parser import CURPParser
from curp_lexer import tokenize_curp

app = Flask(__name__)
parser = CURPParser()

# Memoria virtual para almacenar CURPs validadas
curps_cache = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/validar', methods=['POST'])
def validar_curp():
    """Endpoint para validar una CURP con análisis léxico, sintáctico y semántico"""
    data = request.get_json()
    curp = data.get('curp', '').strip().upper()
    
    if not curp:
        return jsonify({
            'success': False,
            'error': 'No se proporcionó una CURP'
        }), 400
    
    # Verificar en cache (memoria virtual)
    if curp in curps_cache:
        return jsonify({
            'success': True,
            'cached': True,
            'resultado': curps_cache[curp]
        })
    
    # Análisis léxico con tokenización
    from curp_lexer import analizar_estructura_curp, validar_bnf_curp
    
    analisis_lexico = analizar_estructura_curp(curp)
    valido_bnf = validar_bnf_curp(curp)
    
    # Análisis sintáctico
    resultado = parser.analizar_curp(curp)
    
    # Agregar información del análisis léxico
    resultado['analisis_lexico'] = analisis_lexico
    resultado['valido_bnf'] = valido_bnf
    
    if resultado['valida']:
        # Guardar en memoria virtual (cache)
        curps_cache[curp] = resultado
        
        return jsonify({
            'success': True,
            'cached': False,
            'resultado': resultado
        })
    else:
        return jsonify({
            'success': False,
            'error': 'CURP no válida según gramática BNF',
            'detalles': resultado['errores'],
            'analisis_lexico': analisis_lexico
        }), 400

@app.route('/generar', methods=['POST'])
def generar_curp():
    """Endpoint para generar una CURP"""
    data = request.get_json()
    
    required_fields = ['apellido_paterno', 'apellido_materno', 'nombre', 
                      'fecha_nacimiento', 'sexo', 'estado']
    
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({
                'success': False,
                'error': f'Falta el campo: {field}'
            }), 400
    
    try:
        curp = parser.generar_curp(data)
        
        # Validar la CURP generada
        resultado = parser.analizar_curp(curp)
        
        # Guardar en cache
        curps_cache[curp] = resultado
        
        return jsonify({
            'success': True,
            'curp': curp,
            'resultado': resultado
        })
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error al generar CURP: {str(e)}'
        }), 500

@app.route('/cache', methods=['GET'])
def ver_cache():
    """Endpoint para ver CURPs en memoria"""
    return jsonify({
        'total': len(curps_cache),
        'curps': list(curps_cache.keys())
    })

@app.route('/cache/clear', methods=['POST'])
def limpiar_cache():
    """Endpoint para limpiar la memoria cache"""
    curps_cache.clear()
    return jsonify({
        'success': True,
        'message': 'Cache limpiada correctamente'
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Ruta no encontrada'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Error interno del servidor'
    }), 500

if __name__ == '__main__':
    print("🚀 Servidor Flask iniciado")
    print("📍 URL: http://127.0.0.1:5000")
    print("💾 Memoria virtual activada")
    app.run(debug=True, host='0.0.0.0', port=5000)