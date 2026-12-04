from rest_framework.permissions import DjangoModelPermissions


class PermisosPorRol(DjangoModelPermissions):
    """Permisos de Django por modelo, según el grupo (rol) del usuario.

    DjangoModelPermissions deja pasar GET a cualquier usuario autenticado;
    aquí GET y HEAD también exigen el permiso view_<modelo>.

        GET, HEAD   -> view_<modelo>
        POST        -> add_<modelo>
        PUT, PATCH  -> change_<modelo>
        DELETE      -> delete_<modelo>

    No es la clase por defecto de settings porque exige que la vista tenga
    `queryset` y las vistas de auth no lo tienen: cada vista del negocio debe
    declarar `permission_classes = [PermisosPorRol]`. Sin permiso -> 403.
    """

    perms_map = {
        **DjangoModelPermissions.perms_map,
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
    }
