from base.models.cita_model import Citas
from base.models.usuario_model import Usuario
from flask import render_template, redirect, request, session, Blueprint, flash

bp = Blueprint('citas', __name__, url_prefix='/citas')
# controlador de citas
# todas las rutas relacionadas con la gestion de citas y favoritas

# creamos el blueprint para agrupar las rutas de citas
bp = Blueprint('citas', __name__, url_prefix='/citas')

@bp.route('/agregar', methods=['POST'])
# Ruta para agregar una nueva cita. Solo usuarios logueados pueden agregar.
def agregar_citas():
    if 'usuario_id' not in session:
        return redirect('/')
    if not Citas.validar_cita(request.form):
        return redirect('/citas')
    data = {
        'cita': request.form['cita'],
        'autor_id': session['usuario_id']
    }
    Citas.guardar_cita(data)
    return redirect('/citas')

@bp.route('/editar/<int:id>')
def editar_editar(id):
    #ruta para mostrar el formularo de edicion de una cita.
    #solo el autor de la cita puede editar.
    if 'usuario_id' not in session:
        return redirect('/')
    cita = Citas.obtener_por_id(id)
    if not cita or cita.autor_id != session['usuario_id']:
        flash("No tienes permiso para editar esta cita.", 'error')
        return redirect('/citas')
    return render_template('editar_cita.html', cita=cita)


@bp.route('/actualizar_editar', methods=['POST'])
def procesar_editar():
    #procesa la edicon de una cita.
    #solo el autor puede editar y se valida los datos.

    if 'usuario_id' not in session:
        return redirect('/')
    cita_a_editar = Citas.obtener_por_id(request.form['id'])
    if not cita_a_editar or cita_a_editar.autor_id != session['usuario_id']:
        flash("No tienes permiso para editar esta cita.", 'error')
        return redirect('/citas')
    if not Citas.validar_cita(request.form):
        return redirect(f"/citas/editar/{request.form['id']}")
    Citas.actualizar_cita(request.form)
    return redirect('/citas')

@bp.route('/borrar/<int:id>')
def borrar_citas(id):
    #ruta para borrar una cita.
    #solo el autor puede borrar su cita.
    if 'usuario_id' not in session:
        return redirect('/')
    cita_a_borrar = Citas.obtener_por_id(id)
    if not cita_a_borrar or cita_a_borrar.autor_id != session['usuario_id']:
        flash("No tienes permiso para borrar esta cita.", 'error')
        return redirect('/citas')
    Citas.eliminar_cita(id)
    return redirect('/citas')

@bp.route('/perfil')
def ver_perfil():
    # es una ruta la cual muestra el perfil del usuario actual,
    # su citas y el total de publicaciones.
    if 'usuario_id' not in session:
        return redirect('/')
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    citas_usuario = Citas.obtener_por_autor(session['usuario_id'])
    total_citas = len(citas_usuario)
    return render_template('perfil.html', usuario=usuario, citas=citas_usuario, total_citas=total_citas)


# Ruta para agregar una cita a favoritos
@bp.route('/agregar_favorito/<int:cita_id>')
def agregar_favorito(cita_id):
    if 'usuario_id' not in session:
        return redirect('/')
    Citas.agregar_favorito(session['usuario_id'], cita_id)
    return redirect('/citas')

# Ruta para quitar una cita de favoritos
@bp.route('/quitar_favorito/<int:cita_id>')
def quitar_favorito(cita_id):
    if 'usuario_id' not in session:
        return redirect('/')
    Citas.quitar_favorito(session['usuario_id'], cita_id)
    return redirect('/citas')

@bp.route('/')
def dashboard():
    # Esta ruta muestra el dashboard principal con todas las citas y las favoritas del usuario.
    if 'usuario_id' not in session:
        return redirect('/')
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    citas_favoritas = Citas.obtener_favoritas_usuario(session['usuario_id'])
    citas_no_favoritas = Citas.obtener_no_favoritas_usuario(session['usuario_id'])
    return render_template('dashboard.html', usuario=usuario, citas_favoritas=citas_favoritas, citas=citas_no_favoritas)



