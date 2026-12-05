from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.urls import reverse

from .forms import SignupForm, DocumentForm
from .models import Talent, Document


# GET USER ROLE
def get_user_role(user):
    if user.is_superuser:
        return "Admin"

    if user.groups.filter(name="Admin").exists():
        return "Admin"

    if user.groups.filter(name="Staff").exists():
        return "Staff"

    return "User"


# HOME PAGE
def home(request):
    user_role = get_user_role(request.user)

    return render(
        request,
        'djangoapp/Lab 1 Index.html',
        {"user_role": user_role}
    )


# TALENTS PAGE
@login_required
def talents(request):

    user_role = get_user_role(request.user)

    can_add = user_role == "Admin"
    can_edit = user_role in ["Admin", "Staff"]
    can_delete = user_role == "Admin"

    # COOKIE: Get the last search
    last_search = request.COOKIES.get("last_search", "")

    # If a new search is submitted, use it immediately
    search_from_url = request.GET.get("search")

    if search_from_url is not None:
        last_search = search_from_url

    # SESSION: Get the last viewed talent
    recently_viewed_id = request.session.get("recently_viewed_talent")
    recently_viewed_talent = None

    if recently_viewed_id:

        try:
            recently_viewed_talent = Talent.objects.get(
                id=recently_viewed_id
            )

        except Talent.DoesNotExist:
            recently_viewed_talent = None

    # Handle talent create/update
    if request.method == "POST":

        talent_id = request.POST.get("talent_id")
        name = request.POST.get("name")
        email = request.POST.get("email")
        category = request.POST.get("category")
        experience = request.POST.get("experience")
        location = request.POST.get("location")
        description = request.POST.get("message")
        profile_image = request.FILES.get("profile_image")

        if talent_id:

            if not can_edit:
                return HttpResponseForbidden(
                    "You do not have permission to update talents."
                )

            talent = get_object_or_404(
                Talent,
                id=talent_id
            )

            talent.name = name
            talent.email = email
            talent.category = category
            talent.experience = experience
            talent.location = location
            talent.description = description
            if profile_image:
                if talent.profile_image:
                    talent.profile_image.delete(save=False)

                talent.profile_image = profile_image

            talent.save()

        else:

            if not can_add:
                return HttpResponseForbidden(
                    "Only Admin can add new talents."
                )

            Talent.objects.create(
                name=name,
                email=email,
                category=category,
                experience=experience,
                location=location,
                description=description,
                profile_image=profile_image
            )

        return redirect("talents")

    # Get all talents
    talents = Talent.objects.all()

    # Edit talent
    edit_id = request.GET.get("edit")
    edit_talent = None

    if edit_id:

        if not can_edit:
            return HttpResponseForbidden(
                "You do not have permission to edit talents."
            )

        edit_talent = get_object_or_404(
            Talent,
            id=edit_id
        )

    # Selected talent documents
    selected_talent = None
    document_form = None

    documents_id = request.GET.get("documents")

    if user_role in ["Admin", "Staff"] and documents_id:

        selected_talent = get_object_or_404(
            Talent,
            id=documents_id
        )

        # SESSION: Remember this talent
        request.session["recently_viewed_talent"] = selected_talent.id

        recently_viewed_talent = selected_talent

        document_form = DocumentForm()

    response = render(
        request,
        'djangoapp/Lab 1 Talents.html',
        {
            "talents": talents,
            "edit_talent": edit_talent,
            "user_role": user_role,
            "can_add": can_add,
            "can_edit": can_edit,
            "can_delete": can_delete,
            "selected_talent": selected_talent,
            "document_form": document_form,

            # Lab 7
            "recently_viewed_talent": recently_viewed_talent,
            "last_search": last_search,
        }
    )

    # COOKIE: Save the current search
    if search_from_url is not None:

        response.set_cookie(
            "last_search",
            search_from_url,
            max_age=60 * 60 * 24 * 30
        )

    return response


# CONTACT
def contact(request):

    user_role = get_user_role(request.user)

    return render(
        request,
        'djangoapp/Lab 1 Contact.html',
        {"user_role": user_role}
    )


# DELETE TALENT
@login_required
def delete_talent(request, id):

    user_role = get_user_role(request.user)

    if user_role != "Admin":
        return HttpResponseForbidden(
            "Only Admin can delete talents."
        )

    talent = get_object_or_404(
        Talent,
        id=id
    )

    if request.method == "POST":

        for document in talent.documents.all():
            document.uploaded_file.delete(save=False)

        if talent.profile_image:
            talent.profile_image.delete(save=False)

        talent.delete()

    return redirect("talents")


# UPLOAD DOCUMENT
@login_required
def upload_document(request):

    user_role = get_user_role(request.user)

    if user_role not in ["Admin", "Staff"]:
        return HttpResponseForbidden(
            "You do not have permission to upload documents."
        )

    if request.method != "POST":
        return redirect("talents")

    talent_id = request.POST.get("talent_id")

    talent = get_object_or_404(
        Talent,
        id=talent_id
    )

    form = DocumentForm(
        request.POST,
        request.FILES
    )

    if form.is_valid():

        document = form.save(commit=False)
        document.talent = talent
        document.save()

        # Remember this talent in the session
        request.session["recently_viewed_talent"] = talent.id

        return redirect(
            f"{reverse('talents')}?documents={talent.id}"
        )

    talents = Talent.objects.all()

    return render(
        request,
        'djangoapp/Lab 1 Talents.html',
        {
            "talents": talents,
            "edit_talent": None,
            "user_role": user_role,
            "can_add": user_role == "Admin",
            "can_edit": user_role in ["Admin", "Staff"],
            "can_delete": user_role == "Admin",
            "selected_talent": talent,
            "document_form": form,
            "recently_viewed_talent": talent,
            "last_search": request.COOKIES.get(
                "last_search",
                ""
            ),
        }
    )


# DELETE DOCUMENT
@login_required
def delete_document(request, document_id):

    user_role = get_user_role(request.user)

    if user_role != "Admin":
        return HttpResponseForbidden(
            "Only Admin can delete documents."
        )

    document = get_object_or_404(
        Document,
        id=document_id
    )

    talent_id = document.talent.id

    if request.method == "POST":

        document.uploaded_file.delete(save=False)
        document.delete()

    return redirect(
        f"{reverse('talents')}?documents={talent_id}"
    )


# SIGNUP
def signup(request):

    if request.method == 'POST':

        form = SignupForm(request.POST)

        if form.is_valid():

            user = form.save()

            user_group, created = Group.objects.get_or_create(
                name="User"
            )

            user.groups.add(user_group)

            login(request, user)

            return redirect('home')

    else:
        form = SignupForm()

    return render(
        request,
        'djangoapp/signup.html',
        {'form': form}
    )


# LOGIN
def user_login(request):

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            login(
                request,
                form.get_user()
            )

            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(
        request,
        'djangoapp/login.html',
        {'form': form}
    )


# LOGOUT
def user_logout(request):

    if request.method == 'POST':

        logout(request)

        return redirect('login')

    return redirect('home')