#!/usr/bin/env python3
"""Genera guias_glosario.json: guías temáticas para público general + glosario municipal.
Agrupa artículos de codigo_enriched.json por patrones de tema e imprime la
composición para revisión antes de fijar el contenido final.
"""
import json, re, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'site-src', 'data', 'codigo_enriched.json')
SALIDA = os.path.join(ROOT, 'site-src', 'data', 'guias_glosario.json')

d = json.load(open(DATA, encoding='utf-8'))
arts = d['articulos']
VIGENTES = [a for a in arts if not (a.get('anulado') or a.get('derogado'))]

def etiqueta(a):
    return 'Art. %d%s · %s' % (a['numero'], ('-' + a['sufijo']) if a.get('sufijo') else '', (a.get('tema') or '')[:52])

def buscar(regex, limite=None, solo_vigentes=True):
    pool = VIGENTES if solo_vigentes else arts
    res = [a for a in pool if re.search(regex, (a.get('tema') or ''), re.I)]
    res.sort(key=lambda a: (a['numero'], a.get('sufijo') or ''))
    return res[:limite] if limite else res

def buscar_glo(regex, limite=4):
    """Glosario: coincide en tema (curado) y solo si no hay, en el texto completo."""
    res = [a for a in VIGENTES if re.search(regex, (a.get('tema') or ''), re.I)]
    if not res:
        res = [a for a in VIGENTES if re.search(regex, (a.get('texto') or ''), re.I)]
    res.sort(key=lambda a: (a['numero'], a.get('sufijo') or ''))
    return res[:limite] if limite else res

# ---- definición de guías: (id, título, intro, [(subtítulo, regex)]) ----
GUIAS_DEF = [
    ('concejo', 'El Concejo Municipal',
     'El Concejo Municipal es el órgano colegiado que representa a las y los habitantes del cantón: aprueba los reglamentos y el presupuesto, fiscaliza a la administración y decide los asuntos de mayor peso público. Estas páginas reúnen los artículos sobre quiénes lo integran, cómo se organiza y qué reglas siguen sus sesiones y acuerdos.',
     [('Composición, organización y sesiones', r'concejo|regidor|sesion|acuerdo|veto')]),
    ('alcalde', 'El Alcalde y la administración municipal',
     'El Alcalde es la máxima autoridad administrativa del cantón: dirige el gobierno local, nombra al personal y ejecuta lo que el Concejo aprueba. Aquí encontrará los artículos sobre sus funciones, las de los vicealcaldes y las reglas generales de la administración y los nombramientos.',
     [('Funciones del Alcalde y los vicealcaldes', r'alcalde'),
      ('Administración y nombramientos', r'administracion|nombramiento|funcionario|emplead')]),
    ('patentes', 'Patentes y licencias comerciales',
     'Para abrir un negocio en el cantón se requiere la patente comercial que otorga la municipalidad, sujeta a requisitos y a controles sanitarios y de seguridad. Estos artículos explican el régimen de las patentes y licencias.',
     [('Patentes y licencias', r'patente|licencia')]),
    ('tributos', 'Impuestos, tasas y multas municipales',
     'Las municipalidades recaudan tributos para financiar los servicios locales: tasas por servicios, contribuciones especiales y multas por incumplimiento. Estos artículos reúnen las reglas principales de los ingresos municipales.',
     [('Tributos, tasas y multas', r'tasas? |contribucion|multa|ingresos|tribut|patente')]),
    ('finanzas', 'Presupuesto, gasto y contratación',
     'El dinero del cantón se administra con reglas estrictas: presupuesto municipal, tesorería, contabilidad y contratación pública. Estos artículos muestran cómo se planifica, ejecuta y controla el gasto municipal.',
     [('Presupuesto y administración financiera', r'presupuesto|tesoreria|contabilidad|gasto|financiero'),
      ('Contratación pública', r'contratacion|licitacion|compras|adquisicion')]),
    ('recursos', 'Recursos y control de lo municipal',
     'La ciudadanía y los funcionarios cuentan con vías para impugnar decisiones municipales, y hay instancias de control sobre la gestión local. Estos artículos reúnen los recursos y los órganos de fiscalización.',
     [('Recursos e impugnaciones', r'recurso|apelacion|nulidad|revocatoria'),
      ('Control y fiscalización', r'fiscalizacion|contraloria|auditoria|control')]),
    ('territorio', 'Cantones y distritos',
     'Costa Rica se organiza en provincias, cantones y distritos; el código regula la creación de nuevos cantones y distritos y sus límites. Estos artículos reúnen esa normativa.',
     [('Creación y límites', r'creacion|distrito|limite|canton')]),
    ('participacion', 'Participación ciudadana',
     'El código reconoce la participación de la ciudadanía como principio del gobierno local y da herramientas concretas para ejercerla: el plebiscito para revocar al alcalde y las iniciativas reglamentarias. Estos artículos recogen esas vías.',
     [('Participación, consultas e iniciativas', r'participacion|plebiscito|referendum|iniciativa|revocatoria')]),
    ('servicios', 'Servicios municipales',
     'Las municipalidades prestan servicios directos a la comunidad, en forma directa o por concesión. Estos artículos agrupan las reglas sobre esos servicios.',
     [('Servicios y concesiones', r'servicio|concesion|residuo|basura|mercado|cementerio|agua')]),
]

guias = []
print('=== COMPOSICIÓN DE GUÍAS ===')
for gid, titulo, intro, secciones in GUIAS_DEF:
    secs = []
    vistos = set()
    total = 0
    for sub, rx in secciones:
        encontrados = [a for a in buscar(rx) if a['id'] not in vistos]
        if not encontrados:
            print('[%s] SECCIÓN VACÍA OMITIDA: %s' % (gid, sub))
            continue
        for a in encontrados: vistos.add(a['id'])
        total += len(encontrados)
        print('[%s] %s (%d):' % (gid, sub, len(encontrados)))
        for a in encontrados[:14]:
            print('   ', etiqueta(a))
        secs.append({'subtitulo': sub, 'arts': [a['id'] for a in encontrados]})
    guias.append({'id': gid, 'titulo': titulo, 'intro': intro, 'secciones': secs})
    print('  → %s: %d artículos\n' % (titulo, total))

# ---- glosario: (término, definición, regex para artículos) ----
GLOS_DEF = [
    ('Cantón', 'División político-administrativa básica del gobierno local; cada cantón cuenta con su municipalidad y sus autoridades electas.', r'creacion de cantones|canton(?!e)'),
    ('Distrito', 'Subdivisión del cantón; sus habitantes están representados ante el Concejo Municipal por síndicos propietarios y suplentes.', r'distrito|sindico'),
    ('Concejo Municipal', 'Órgano colegiado deliberativo integrado por regidores que ejerce la potestad legislativa y de control dentro del cantón.', r'concejo municipal|concejo'),
    ('Regidor', 'Integrante del Concejo Municipal, electo popularmente; los regidores propietarios y suplentes conforman el órgano deliberativo.', r'regidor'),
    ('Síndico', 'Representante de los distritos ante el Concejo Municipal, con voz en los asuntos de interés de su distrito.', r's[íi]ndico'),
    ('Alcalde', 'Máxima autoridad ejecutiva y administrativa de la municipalidad; dirige el gobierno local, nombra y remueve personal y ejecuta los acuerdos del Concejo.', r'alcalde'),
    ('Vicealcalde', 'Funcionario electo que sustituye temporalmente al alcalde en sus ausencias y colabora en la administración.', r'vicealcalde'),
    ('Cabildo', 'Reunión pública convocada con la ciudadanía para conocer y atender asuntos de interés cantonal, prevista entre las atribuciones del Concejo.', r'cabildo'),
    ('Plebiscito', 'Consulta popular mediante la cual la ciudadanía del cantón aprueba o rechaza una decisión municipal; incluye el plebiscito para revocar al alcalde.', r'plebiscito|referendum|consulta popular'),
    ('Referéndum', 'Consulta popular para ratificar o derogar decisiones municipales sometidas a la voluntad ciudadana.', r'referendum|plebiscito|consulta popular'),
    ('Patente comercial', 'Autorización que otorga la municipalidad para operar un negocio en el cantón, sujeta a requisitos de salubridad y seguridad.', r'patente'),
    ('Licencia', 'Autorización municipal para ejercer actividades específicas reguladas por el cantón.', r'licencia'),
    ('Impuesto sobre bienes inmuebles', 'Tributo que recae sobre la propiedad de bienes inmuebles ubicados en el cantón.', r'bienes inmuebles'),
    ('Tasa', 'Pago que hace el usuario por un servicio municipal prestado de manera individualizada.', r'tasas|servicio'),
    ('Contribución especial', 'Cargo que se aplica a quienes reciben un beneficio especial derivado de una obra o mejora pública.', r'contribucion'),
    ('Sanción municipal', 'Medida punitiva o correctiva que aplican las autoridades municipales por infracción a los reglamentos del cantón.', r'sancion|infraccion'),
    ('Policía administrativa municipal', 'Facultad preventiva y de ejecución inmediata para hacer cumplir los reglamentos y acuerdos municipales.', r'policia'),
    ('Veto', 'Rechazo del alcalde a determinados acuerdos del Concejo Municipal; el Concejo puede insistir con una votación calificada.', r'veto'),
    ('Anulación de acuerdos', 'Facultad del Concejo de anular sus acuerdos, con carácter retroactivo en los casos y con la votación calificada que exige el código.', r'anular|anulaci|retroactiv'),
    ('Reglamento autónomo', 'Reglamento que dicta el propio Concejo para organizar su funcionamiento interno.', r'autonomo|reglamento'),
    ('Transitorio', 'Disposición final de la ley con vigencia limitada en el tiempo, para dar cumplimiento gradual a sus mandatos; el sitio los reúne en la pestaña «Transitorios».', r'transitorio'),
    ('Concesión de servicios municipales', 'Contrato mediante el cual una municipalidad encarga a un tercero la prestación de un servicio público local.', r'concesion'),
]
glosario = []
print('=== GLOSARIO (verificación de artículos asociados) ===')
for term, defin, rx in GLOS_DEF:
    encontrados = [] if term == 'Transitorio' else buscar_glo(rx)
    print('%-38s → %s' % (term, ', '.join('Art. %d%s' % (a['numero'], ('-' + a['sufijo']) if a.get('sufijo') else '') for a in encontrados) or '(sin enlaces)'))
    glosario.append({'termino': term, 'def': defin, 'arts': [a['id'] for a in encontrados]})

json.dump({'guias': guias, 'glosario': glosario}, open(SALIDA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\nGuardado:', SALIDA, '(%d guías, %d términos)' % (len(guias), len(glosario)))
