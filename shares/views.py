from .models import Recipe, Comment, Like
from django.db.models import Q
from .models import *
import re
from django.shortcuts import render, redirect
from django.contrib import messages, auth
from django.contrib.auth import logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.core.mail import send_mail

@login_required(login_url='login')
def home(request):
    return render(request, 'index.html')


@login_required(login_url='login')
def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message_content = request.POST.get('message')

        # Check if all required fields are provided
        if not name or not email or not message_content:
            messages.error(request, "All fields are required")
            return render(request, 'index.html')

        # Validate email format
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            messages.error(request, "Invalid email address")
            return render(request, 'index.html')

        subject = f"New message from {name} ({email})"
        message_body = f"Name: {name}\nEmail: {email}\n\n{message_content}"
        from_email = ''
        recipient_list = ['']

        try:
            # Attempt to send the email
            send_mail(subject, message_body, from_email, recipient_list)
            # If successful, add success message
            messages.success(
                request, "Your message has been sent successfully!")
        except Exception as e:
            # If there's an error, add error message
            messages.error(
                request, "There was an error sending your message. Please try again later.")

        # Redirect to the same page or another page after submission
        return redirect('contact')

    return render(request, 'contact.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = auth.authenticate(request, username=username, password=password)

        if user is not None:
            auth.login(request, user)
            # messages.success(request, 'You are now logged in.')
            # Replace 'home' with the name of your homepage view
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')


def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST.get('password2')  # Confirm password field
        phone_number = request.POST.get('phone_number')  # Phone number field

        if len(username) < 6:
            messages.error(
                request, "Username must be at least 6 characters long")
            return redirect('signup')

        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            messages.error(request, "Invalid email address")
            return redirect('signup')

        password_pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'
        if not re.match(password_pattern, password1):
            messages.error(
                request, "Password must be at least 8 characters long, include numbers, special characters, one uppercase letter, and one lowercase letter.")
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect('signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already taken")
            return redirect('signup')

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('signup')
        user = User.objects.create_user(
            username=username, email=email, password=password1)
        user.save()
        messages.success(request, "User added Successfully")
        return redirect('signup')

    return render(request, 'signup.html')


def logout_view(request):
    logout(request)
    return redirect('home')


def recipe_list(request):
    recipes = Recipe.objects.all()
    return render(request, 'recipe_list.html', {'recipes': recipes})


def search_recipes(request):
    query = request.GET.get('q', '')  # Get the search query from the request
    if query:
        filtered_recipes = Recipe.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query))
    else:
        filtered_recipes = Recipe.objects.all()  # If no query, return all recipes

    # Prepare the data to send back as JSON
    recipe_data = []
    for recipe in filtered_recipes:
        recipe_data.append({
            'id': recipe.id,
            'title': recipe.title,
            # Only show part of the description
            'description': recipe.description[:100],
            'author': recipe.author.username,
            'created_at': recipe.created_at.strftime('%B %d, %Y'),
        })

    return JsonResponse({'recipes': recipe_data})


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    comments = recipe.comments.all()
    return render(request, 'recipe_detail.html', {'recipe': recipe, 'comments': comments})


@login_required
def add_recipe(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        ingredients = request.POST.get('ingredients')
        instructions = request.POST.get('instructions')
        video = request.FILES.get('video')
        image = request.FILES.get('image')  # Getting the image from the form

        # Create and save the new recipe
        recipe = Recipe.objects.create(
            title=title,
            description=description,
            ingredients=ingredients,
            instructions=instructions,
            video=video,
            image=image,  # Save the image
            author=request.user
        )
        return redirect('recipe_detail', pk=recipe.pk)

    return render(request, 'add_recipe.html')


@login_required
def add_comment(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:  # Check if content is provided
            Comment.objects.create(
                recipe=recipe,
                user=request.user,
                content=content
            )
        return redirect('recipe_detail', pk=recipe.pk)
    return redirect('recipe_detail', pk=recipe.pk)


@login_required
def like_recipe(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    Like.objects.get_or_create(user=request.user, recipe=recipe)
    return redirect('recipe_detail', pk=recipe.pk)


@login_required
def edit_recipe(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, author=request.user)
    if request.method == 'POST':
        recipe.title = request.POST.get('title')
        recipe.description = request.POST.get('description')
        recipe.ingredients = request.POST.get('ingredients')
        recipe.instructions = request.POST.get('instructions')
        if 'video' in request.FILES:
            recipe.video = request.FILES.get('video')
        if 'image' in request.FILES:
            recipe.image = request.FILES.get('image')
        recipe.save()
        return redirect('recipe_detail', pk=recipe.pk)
    return render(request, 'edit_recipe.html', {'recipe': recipe})


@login_required
def delete_recipe(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, author=request.user)
    if request.method == 'POST':
        recipe.delete()
        return redirect('recipe_list')
    return render(request, 'delete_recipe.html', {'recipe': recipe})
