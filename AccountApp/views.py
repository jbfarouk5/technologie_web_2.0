from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .models import Specialty


def Home(request, name=None):
    greeting = 'Hello, welcome to the Home page!'
    if name is not None:
        greeting = f'Hello, {name}!'
    return HttpResponse(greeting, content_type='text/plain; charset=utf-8')


def ListSpecialties(request):
    return render(
        request,
        'accounts/list_specialty.html',
        {'specialties': Specialty.objects.order_by('name', 'pk')},
    )


def DetailsSpecialty(request, id):
    specialty = get_object_or_404(Specialty, pk=id)
    return render(
        request,
        'accounts/details_specialty.html',
        {'specialty': specialty},
    )


class ListSpecialtyView(LoginRequiredMixin, ListView):
    model = Specialty
    template_name = 'accounts/list_specialty.html'
    context_object_name = 'specialties'
    ordering = ('name', 'pk')


class SpecialtyFormMixin:
    model = Specialty
    template_name = 'accounts/form.html'
    fields = ['name']
    success_url = reverse_lazy('listSpecialties')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['name'].widget.attrs.update({
            'placeholder': 'Ex. : Cardiologie',
            'aria-describedby': 'name-hint',
        })
        return form


class AddSpecialtyView(SpecialtyFormMixin, CreateView):
    pass


class UpdateSpecialtyView(SpecialtyFormMixin, UpdateView):
    extra_context = {'is_update': True}


class DeleteSpecialtyView(DeleteView):
    model = Specialty
    template_name = 'accounts/confirm_delete_specialty.html'
    context_object_name = 'specialty'
    success_url = reverse_lazy('listSpecialties')
