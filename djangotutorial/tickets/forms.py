from django import forms
from django.contrib.auth.models import User

from .models import Ticket, TicketComment


class TicketCreateForm(forms.ModelForm):
    # El cliente solo define el contenido funcional del ticket.
    # client, agent y status se controlan desde el backend.
    class Meta:
        model = Ticket
        fields = ("title", "description", "priority")


class TicketAssignAndStatusForm(forms.ModelForm):
    # Arranca vacio para no exponer usuarios no agentes por defecto.
    agent = forms.ModelChoiceField(
        queryset=User.objects.none(),
        required=False,
        help_text="Solo usuarios del grupo agente.",
    )

    class Meta:
        model = Ticket
        fields = ("agent", "status", "priority")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Limita la asignacion a usuarios del grupo "agente".
        self.fields["agent"].queryset = User.objects.filter(groups__name="agente").distinct()


class TicketCommentForm(forms.ModelForm):
    class Meta:
        model = TicketComment
        fields = ("body",)
        widgets = {
            "body": forms.Textarea(attrs={"rows": 3}),
        }
