from django.contrib.admin import AdminSite
from django.utils.translation import gettext_lazy as _

from .models import User


class HocetAdminSite(AdminSite):
    site_header = _("HOCET Administration")
    site_title = _("HOCET Admin")
    index_title = _("Usimamizi wa Maudhui ya HOCET")

    def has_permission(self, request):
        user = request.user
        return (
            user.is_active
            and user.is_staff
            and (user.is_superuser or user.role == User.Roles.ADMIN)
        )


hocet_admin_site = HocetAdminSite(name="hocet_admin")
