from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import TicketAssignAndStatusForm, TicketCommentForm, TicketCreateForm
from .models import Ticket


def _is_admin(user):
    return user.is_superuser or user.groups.filter(name="administrador").exists()


def _is_agent(user):
    return user.groups.filter(name="agente").exists()


def _is_client(user):
    return user.groups.filter(name="cliente").exists()


# select_related evita queries extra al mostrar client/agent en la tabla.

@login_required
def ticket_list(request):
    user = request.user
    tickets = Ticket.objects.select_related("client", "agent")

    if _is_admin(user):
        filtered = tickets
    elif _is_agent(user):
        filtered = tickets.filter(Q(agent=user) | Q(agent__isnull=True))
    else:
        filtered = tickets.filter(client=user)

    return render(request, "tickets/ticket_list.html", {"tickets": filtered})


@login_required
def ticket_create(request):
    if not (_is_client(request.user) or _is_admin(request.user)):
        return HttpResponseForbidden("No tienes permisos para crear tickets.")

    if request.method == "POST":
        form = TicketCreateForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.client = request.user
            ticket.save()
            messages.success(request, "Ticket creado correctamente.")
            return redirect("tickets:ticket_detail", pk=ticket.pk)
    else:
        form = TicketCreateForm()

    return render(request, "tickets/ticket_create.html", {"form": form})


@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket.objects.select_related("client", "agent"), pk=pk)
    user = request.user

    can_view = _is_admin(user) or ticket.client_id == user.id or ticket.agent_id == user.id
    if not can_view:
        return HttpResponseForbidden("No tienes permisos para ver este ticket.")

    if request.method == "POST":
        comment_form = TicketCommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.ticket = ticket
            comment.author = user
            comment.save()
            messages.success(request, "Comentario agregado.")
            return redirect("tickets:ticket_detail", pk=ticket.pk)
    else:
        comment_form = TicketCommentForm()

    context = {
        "ticket": ticket,
        "comments": ticket.comments.select_related("author"),
        "comment_form": comment_form,
        "can_manage": _is_admin(user) or _is_agent(user),
    }
    return render(request, "tickets/ticket_detail.html", context)


@login_required
def ticket_manage(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    user = request.user

    if not (_is_admin(user) or _is_agent(user)):
        return HttpResponseForbidden("No tienes permisos para gestionar tickets.")

    if request.method == "POST":
        form = TicketAssignAndStatusForm(request.POST, instance=ticket)
        if form.is_valid():
            updated_ticket = form.save(commit=False)
            if _is_agent(user) and not _is_admin(user):
                updated_ticket.agent = user
            updated_ticket.save()
            messages.success(request, "Ticket actualizado.")
            return redirect("tickets:ticket_detail", pk=ticket.pk)
    else:
        form = TicketAssignAndStatusForm(instance=ticket)

    return render(request, "tickets/ticket_manage.html", {"form": form, "ticket": ticket})
