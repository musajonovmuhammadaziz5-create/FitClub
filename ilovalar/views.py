from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import RegistrationForm
from .models import BankCard, MembershipPlan, Trainer, UserSubscription, WorkoutType


def landing_page(request):
    return render(request, 'ilovalar/landing.html')


def home(request):
    context = {
        'trainers': Trainer.objects.all(),
        'workouts': WorkoutType.objects.all(),
        'plans': MembershipPlan.objects.all(),
        'form': RegistrationForm(),
    }
    return render(request, 'ilovalar/home.html', context)


def trainer_detail(request, trainer_id):
    trainer = get_object_or_404(Trainer, pk=trainer_id)
    context = {
        'trainer': trainer,
    }
    return render(request, 'ilovalar/trainer_detail.html', context)


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Ro\'yxatdan o\'tdingiz va tizimga kirdingiz.')
            return redirect('home')
    else:
        form = RegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def buy_membership(request, plan_id):
    plan = get_object_or_404(MembershipPlan, pk=plan_id)

    if request.method == 'GET':
        return render(request, 'ilovalar/payment.html', {'plan': plan})

    payment_method = request.POST.get('payment_method', 'cash')
    amount_text = request.POST.get('amount') or str(plan.price)
    full_name = (request.POST.get('full_name') or '').strip()
    card_number = (request.POST.get('card_number') or '').strip()

    if not full_name:
        full_name = request.user.get_full_name() or request.user.username

    try:
        amount = Decimal(amount_text)
    except (InvalidOperation, TypeError, ValueError):
        messages.error(request, 'To`lov summasi noto`g`ri kiritildi.')
        return redirect('buy_membership', plan_id=plan.id)

    if payment_method == 'card':
        if not card_number:
            messages.error(request, 'Karta raqamini kiriting.')
            return redirect('buy_membership', plan_id=plan.id)

        normalized_card = ''.join(ch for ch in card_number if ch.isdigit())
        card = BankCard.objects.filter(owner_name__iexact=full_name).filter(card_number__icontains=normalized_card).first()
        if not card:
            messages.error(request, 'Karta mavjud emas.')
            return redirect('buy_membership', plan_id=plan.id)
        if card.balance < amount:
            messages.error(request, 'Kartada yetarli mablag` mavjud emas.')
            return redirect('buy_membership', plan_id=plan.id)
        card.balance -= amount
        card.save(update_fields=['balance'])

    elif payment_method != 'cash':
        messages.error(request, 'To`lov usuli tanlanmadi.')
        return redirect('buy_membership', plan_id=plan.id)

    today = timezone.localdate()
    subscription, _ = UserSubscription.objects.get_or_create(user=request.user)
    subscription.plan = plan
    subscription.start_date = today
    subscription.end_date = today + timedelta(days=plan.duration_days)
    subscription.is_active = True
    subscription.save()

    payment_label = 'Naqt pul' if payment_method == 'cash' else 'Karta'
    messages.success(request, f'{plan.name} abonementi muvaffaqiyatli sotib olindi. To`lov usuli: {payment_label}.')
    return redirect('dashboard')


@login_required
def dashboard(request):
    try:
        subscription = request.user.subscription
    except UserSubscription.DoesNotExist:
        subscription = None

    context = {
        'subscription': subscription,
    }
    return render(request, 'ilovalar/dashboard.html', context)
