from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from ..models import Mahasiswa, GradeHistory


@login_required
def grade_history_view(request, pk):
    mahasiswa = get_object_or_404(Mahasiswa, pk=pk)

    # Permission: staff can view any, mahasiswa can view their own
    if not request.user.is_staff:
        # If user is mahasiswa and owns the profile, allow
        if not (getattr(request.user, 'role', None) == request.user.Role.MAHASISWA and getattr(request.user, 'mahasiswa_profile', None) == mahasiswa):
            raise PermissionDenied()

    qs = GradeHistory.objects.filter(grade__krs__mahasiswa=mahasiswa).select_related('changed_by', 'grade__matakuliah')

    return render(request, 'core/grade_history.html', {'mahasiswa': mahasiswa, 'history': qs})
