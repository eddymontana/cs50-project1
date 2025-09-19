import markdown2
import random
from django.shortcuts import render, redirect
from django.urls import reverse

from . import util
from .forms import NewPageForm

def index(request):
    """
    Renders the index page, listing all available encyclopedia entries.
    """
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request, title):
    """
    Displays a single encyclopedia entry, converting Markdown content to HTML.
    If the entry does not exist, it renders an error page.
    """
    entry_content = util.get_entry(title)
    if entry_content is None:
        return render(request, "encyclopedia/error.html", {
            "message": f"The page '{title}' does not exist."
        })
    else:
        html_content = markdown2.markdown(entry_content)
        return render(request, "encyclopedia/entry.html", {
            "title": title,
            "content": html_content
        })

def search(request):
    """
    Handles search queries from the search bar.
    Redirects to an exact match or displays a list of partial matches.
    """
    if request.method == "POST":
        query = request.POST.get("q").strip()
        entry_content = util.get_entry(query)
        
        if entry_content is not None:
            return redirect("entry", title=query)
        else:
            all_entries = util.list_entries()
            results = [entry for entry in all_entries if query.lower() in entry.lower()]
            return render(request, "encyclopedia/search_results.html", {
                "results": results,
                "query": query
            })
    else:
        # If someone tries to access /search/ directly, redirect to the homepage
        return redirect("index")

def create(request):
    """
    Handles the creation of a new encyclopedia page.
    Displays a form and validates the submitted data.
    """
    if request.method == "POST":
        form = NewPageForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            content = form.cleaned_data["content"]
            if util.get_entry(title) is not None:
                # Page with this title already exists
                return render(request, "encyclopedia/create.html", {
                    "form": form,
                    "message": "An encyclopedia entry with this title already exists."
                })
            else:
                util.save_entry(title, content)
                return redirect(reverse("entry", args=[title]))
    else:
        # Display the empty form for a GET request
        return render(request, "encyclopedia/create.html", {
            "form": NewPageForm()
        })

def edit(request, title):
    """
    Handles the editing of an existing encyclopedia page.
    """
    if request.method == "POST":
        form = NewPageForm(request.POST)
        if form.is_valid():
            new_content = form.cleaned_data["content"]
            util.save_entry(title, new_content)
            return redirect(reverse("entry", args=[title]))
    else:
        # For a GET request, pre-populate the form with existing content
        entry_content = util.get_entry(title)
        if entry_content is None:
            return render(request, "encyclopedia/error.html", {
                "message": f"The page '{title}' does not exist and cannot be edited."
            })
        form = NewPageForm(initial={'title': title, 'content': entry_content})
        return render(request, "encyclopedia/edit.html", {
            "title": title,
            "form": form
        })

def random_page(request):
    """
    Redirects the user to a random encyclopedia entry.
    """
    entries = util.list_entries()
    random_entry = random.choice(entries)
    return redirect(reverse("entry", args=[random_entry]))
