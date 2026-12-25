import secrets

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from . import services
from .models import Buddy, DailySteps, Profile, Workout


def shared_today(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    today = timezone.localdate()
    workouts = Workout.objects.filter(user=user, created_at__date=today)
    stats = []
    if profile.share_calories:
        stats.append(('calories', workouts.aggregate(t=Sum('calories'))['t'] or 0))
    if profile.share_minutes:
        stats.append(('minutes', sum(services.minutes(w.duration_seconds) for w in workouts)))
    if profile.share_steps:
        row = DailySteps.objects.filter(user=user, date=today).first()
        stats.append(('steps', row.steps if row else 0))
    return {'name': user.first_name or user.username, 'avatar': profile.avatar, 'stats': stats}


@login_required
def together(request):
    me = request.user
    profile, _ = Profile.objects.get_or_create(user=me)
    if not profile.code:
        profile.code = secrets.token_hex(4).upper()
        profile.save(update_fields=['code'])
    mine = Buddy.objects.filter(Q(sender=me) | Q(receiver=me))

    if request.method == 'POST':
        action, pk = request.POST.get('action'), request.POST.get('pk')
        if action == 'invite':
            code = request.POST.get('code', '').strip().upper()
            other = Profile.objects.filter(code=code).exclude(user=me).first() if code else None
            if other and not mine.filter(Q(sender=other.user) | Q(receiver=other.user)).exists():
                Buddy.objects.create(sender=me, receiver=other.user)
                messages.success(request, 'Request sent.')
            else:
                messages.error(request, 'That code did not work, or you are already connected.')
        elif action == 'accept':
            mine.filter(pk=pk, receiver=me).update(accepted=True)
        elif action == 'remove':
            mine.filter(pk=pk).delete()
        elif action == 'sharing':
            for field in ('share_calories', 'share_minutes', 'share_steps'):
                setattr(profile, field, field in request.POST)
            profile.save()
        return redirect('together')

    buddies, incoming = [], []
    for link in mine:
        other = link.receiver if link.sender == me else link.sender
        if link.accepted:
            buddies.append({'pk': link.pk, **shared_today(other)})
        elif link.receiver == me:
            incoming.append({'pk': link.pk, 'name': other.first_name or other.username})
    return render(request, 'tracker/together.html',
                  {'profile': profile, 'buddies': buddies, 'incoming': incoming})
