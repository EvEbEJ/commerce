from django.shortcuts import render
from django.http import HttpResponseRedirect
from django.urls import reverse

from random import choice
import markdown2 as md2

from . import util

def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request, title):
    try:
        content = md2.markdown(util.get_entry(title))
    except:
        content = None
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": content
    })

def search(request):
    query = request.GET["q"]
    results = []
    for entry in util.list_entries():
        if query.lower() in entry.lower():
            results.append(entry)
    return render(request, "encyclopedia/search.html", {
        "entries": results
    })

def new_page(request):
    if request.method == 'GET':
        return render(request, "encyclopedia/new.html")
    else:
        title = request.POST["title"]
        content = request.POST["content"]
        if title.lower() in (entry.lower() for entry in util.list_entries()):
            return render(request, "encyclopedia/new.html", {
                "error": "Entry already exists"
            })
        elif not title or not content:
            return render(request, "encyclopedia/new.html", {
                "error": "Missing field(s)"
            })
        else:
            util.save_entry(title, content)
            return HttpResponseRedirect(reverse('entry', args=[title]))

def edit_page(request, title):
    if request.method == 'GET':
        content = util.get_entry(title)
        if title.lower() not in (entry.lower() for entry in util.list_entries()) or not title or not content:
            return HttpResponseRedirect(reverse("new page"))
        return render(request, "encyclopedia/edit.html", {
            "title": title,
            "content": content
        })
    else:
        content = bytes(request.POST["content"], "utf8")
        if title.lower() not in (entry.lower() for entry in util.list_entries()) or not title or not content:
            return HttpResponseRedirect(reverse("new page"))
        else:
            util.save_entry(title, content)
            return HttpResponseRedirect(reverse("entry", args=[title]))

def random_page(request):
    title = choice(util.list_entries())
    return HttpResponseRedirect(reverse("entry", args=[title]))


