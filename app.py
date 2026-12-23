import random

import redis
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)

# Connect to the database container. "redis" is its name in compose.yaml.
database = redis.Redis(host="redis", decode_responses=True)

# The flash cards. To add one, copy a whole block from { to }, and change the words.
CARDS = [

    # ---------- DevOps basics ----------
    {
        "topic": "DevOps basics",
        "term": "DevOps",
        "meaning": "A way of working where the people who write software and the people who run it work as one team, so changes reach users quickly and safely.",
        "like": "A restaurant where the chefs and waiters talk all night, instead of passing notes under a door.",
        "example": "Developers help fix live problems, and operations people help plan new features.",
    },
    {
        "topic": "DevOps basics",
        "term": "Automation",
        "meaning": "Letting a computer do a repeated task, so it is done the same way every time.",
        "like": "A washing machine: you press start, and it follows the same steps each time.",
        "example": "A script that backs up a database every night at 2am.",
    },
    {
        "topic": "DevOps basics",
        "term": "Deployment",
        "meaning": "Putting a version of your software somewhere it can run and be used.",
        "like": "Moving a finished cake from the kitchen to the shop window.",
        "example": "Copying version 2 of a website to the live server.",
    },
    {
        "topic": "DevOps basics",
        "term": "Environment",
        "meaning": "A place where the app runs. Teams often have three: development (build it), staging (practise), and production (real users).",
        "like": "A play has rehearsals, then a dress rehearsal, then opening night.",
        "example": "You test a new login page in staging before real users see it in production.",
    },
    {
        "topic": "DevOps basics",
        "term": "Rollback",
        "meaning": "Going back to the last version that worked after a new version causes problems.",
        "like": "Pressing undo.",
        "example": "Version 5 crashes, so you put version 4 back while you find the cause.",
    },

    # ---------- Linux ----------
    {
        "topic": "Linux",
        "term": "Linux",
        "meaning": "A free operating system, like Windows or macOS. Most servers and cloud machines use it.",
        "like": "The engine under the bonnet: users don't see it, but it makes everything move.",
        "example": "Ubuntu is one kind of Linux. WSL lets you run it inside Windows.",
    },
    {
        "topic": "Linux",
        "term": "Terminal",
        "meaning": "A window where you type commands instead of clicking buttons.",
        "like": "Sending the computer a text message that says exactly what you want.",
        "example": "Type ls and press Enter to list the files in the current folder.",
    },
    {
        "topic": "Linux",
        "term": "Folder path",
        "meaning": "The address of a file or folder on the computer. The command cd moves you to one, and pwd shows where you are now.",
        "like": "A street address for a file.",
        "example": "/home/ada/notes.txt is a file inside the folder ada, which is inside the folder home.",
    },
    {
        "topic": "Linux",
        "term": "File permissions",
        "meaning": "Rules that say who can read, change or run a file.",
        "like": "Some keys open every door in a building. Others open only one.",
        "example": "chmod +x backup.sh allows the file backup.sh to be run as a program.",
    },
    {
        "topic": "Linux",
        "term": "sudo",
        "meaning": "A word you put before a command to run it with administrator power. Use it carefully, because it can change or delete system files.",
        "like": "Borrowing the building manager's master key for one job.",
        "example": "sudo apt install unzip installs the program unzip.",
    },

    # ---------- Git ----------
    {
        "topic": "Git",
        "term": "Git",
        "meaning": "A tool that remembers every saved version of your files, so you can look back or undo.",
        "like": "Save points in a video game.",
        "example": "You break something today, so you go back to how the files were yesterday.",
    },
    {
        "topic": "Git",
        "term": "Repository",
        "meaning": "A project folder that Git is watching. People often say \"repo\" for short.",
        "like": "A photo album that also remembers every change made to it.",
        "example": "git init turns a normal folder into a repository.",
    },
    {
        "topic": "Git",
        "term": "Commit",
        "meaning": "One saved step in your project's history, with a short message that says what changed.",
        "like": "Taking a photo of your work and writing a note on the back.",
        "example": "git commit -m \"Fix the login button\"",
    },
    {
        "topic": "Git",
        "term": "Branch",
        "meaning": "A separate line of work, so you can try changes without touching the main version.",
        "like": "Writing on a photocopy instead of the original page.",
        "example": "git switch -c new-menu makes a branch called new-menu and moves you to it.",
    },
    {
        "topic": "Git",
        "term": "GitHub",
        "meaning": "A website that stores Git repositories online, so people can share and work on them together.",
        "like": "Git is the camera. GitHub is where you share the album.",
        "example": "git push sends your new commits up to GitHub.",
    },
    {
        "topic": "Git",
        "term": "Pull request",
        "meaning": "Asking your team to check your changes before they join the main version. People often say \"PR\" for short.",
        "like": "Asking a friend to read your letter before you post it.",
        "example": "You push a branch to GitHub, open a pull request, and a teammate approves it.",
    },

    # ---------- Docker ----------
    {
        "topic": "Docker",
        "term": "Container",
        "meaning": "A running app in its own box, together with everything it needs.",
        "like": "A packed lunch: the food, fork and napkin are all in the box, so you can eat anywhere.",
        "example": "The app you are using now can run inside a container.",
    },
    {
        "topic": "Docker",
        "term": "Image",
        "meaning": "The packed, read-only package that a container is started from. One image can start many containers.",
        "like": "The image is the recipe and ingredients in a kit. The container is the meal you make from it.",
        "example": "docker build -t my-app . makes an image called my-app.",
    },
    {
        "topic": "Docker",
        "term": "Dockerfile",
        "meaning": "A text file with the steps Docker follows to build an image.",
        "like": "A recipe card.",
        "example": "The line FROM python:3.13-slim means: start with a small system that already has Python.",
    },
    {
        "topic": "Docker",
        "term": "Port mapping",
        "meaning": "Joining a door on your computer to a door on the container, so you can reach the app inside.",
        "like": "A receptionist who forwards calls to the right room.",
        "example": "In -p 8000:8000, the first number is your computer and the second is the container.",
    },
    {
        "topic": "Docker",
        "term": "Volume",
        "meaning": "Storage kept outside the container, so the data is still there after the container is removed.",
        "like": "Keeping your papers in a cupboard, not in a hotel room you will check out of.",
        "example": "A database container saves its data in a volume.",
    },
    {
        "topic": "Docker",
        "term": "Docker Compose",
        "meaning": "A tool that starts all the containers an app needs with one command. You list them in a file called compose.yaml.",
        "like": "A conductor who brings in every musician at once, instead of you calling each one.",
        "example": "docker compose up starts this website and its database together.",
    },
    {
        "topic": "Docker",
        "term": "Docker network",
        "meaning": "A private connection that lets containers talk to each other by name.",
        "like": "An office phone system: you dial a colleague's name, and people outside can't call in.",
        "example": "This app finds its database by using the name redis.",
    },
    {
        "topic": "Docker",
        "term": "Docker Hub",
        "meaning": "A website that stores Docker images, so anyone you allow can download and run them. A place like this is called a registry.",
        "like": "An app store for images.",
        "example": "docker push uploads your image. docker pull downloads one.",
    },

    # ---------- CI/CD ----------
    {
        "topic": "CI/CD",
        "term": "Continuous integration (CI)",
        "meaning": "Everyone adds their code to the shared project often, and it is built and tested automatically each time.",
        "like": "Tasting the soup after each ingredient, not only at the end.",
        "example": "You push code to GitHub, and the tests start by themselves.",
    },
    {
        "topic": "CI/CD",
        "term": "Continuous delivery (CD)",
        "meaning": "Code that passes the tests is always kept ready to release. If it goes live with no person pressing a button, that is called continuous deployment.",
        "like": "Parcels are packed and by the door, ready to leave at any time.",
        "example": "The new version passes its tests, and a manager clicks Release.",
    },
    {
        "topic": "CI/CD",
        "term": "Pipeline",
        "meaning": "The list of automatic steps that code passes through on its way to users.",
        "like": "A car wash: soap, rinse, then dry, always in the same order.",
        "example": "Build the app, test it, then deploy it.",
    },
    {
        "topic": "CI/CD",
        "term": "Automated test",
        "meaning": "Code that checks whether other code does what it should.",
        "like": "A smoke alarm that checks the air for you all day.",
        "example": "A test checks that 2 + 2 gives 4 in a calculator app.",
    },
    {
        "topic": "CI/CD",
        "term": "GitHub Actions",
        "meaning": "A tool inside GitHub that runs pipelines for you. You write the steps in a YAML file.",
        "like": "A helper who follows your checklist each time you hand in work.",
        "example": "A file in the folder .github/workflows runs your tests on every push.",
    },

    # ---------- Cloud and Terraform ----------
    {
        "topic": "Cloud and Terraform",
        "term": "Cloud computing",
        "meaning": "Renting computers, storage and other services over the internet instead of buying your own.",
        "like": "Taking a taxi when you need one instead of owning a car.",
        "example": "AWS, Microsoft Azure and Google Cloud are the best-known providers.",
    },
    {
        "topic": "Cloud and Terraform",
        "term": "Virtual machine",
        "meaning": "A complete computer made of software, with its own operating system, running on a real computer.",
        "like": "A flat inside a large building: it has its own front door and kitchen.",
        "example": "An EC2 instance is a virtual machine on AWS.",
    },
    {
        "topic": "Cloud and Terraform",
        "term": "Infrastructure as Code",
        "meaning": "Describing your servers and networks in files, then letting a tool create them.",
        "like": "An architect's plan: anyone with the plan can build the same house.",
        "example": "One file describes three servers, and a tool builds all three.",
    },
    {
        "topic": "Cloud and Terraform",
        "term": "Terraform",
        "meaning": "A popular Infrastructure as Code tool. You describe what you want, and it creates it.",
        "like": "Ordering from a menu: you say what you want, not how to cook it.",
        "example": "terraform plan shows what will change. terraform apply makes the change.",
    },
    {
        "topic": "Cloud and Terraform",
        "term": "Scaling",
        "meaning": "Adding or removing computing power to match how busy your app is.",
        "like": "A shop opens more tills when the queue gets long.",
        "example": "An online shop runs 2 servers on a normal day and 10 on a big sale day.",
    },

    # ---------- Kubernetes ----------
    {
        "topic": "Kubernetes",
        "term": "Kubernetes",
        "meaning": "A system that runs many containers across many computers and keeps them healthy. It is often written K8s.",
        "like": "The conductor of an orchestra, where each container is a musician.",
        "example": "A container crashes at night, and Kubernetes starts a new one without waking anyone.",
    },
    {
        "topic": "Kubernetes",
        "term": "Cluster",
        "meaning": "A group of computers that Kubernetes uses together as one.",
        "like": "A football team: many players, one team.",
        "example": "A small cluster might have three computers.",
    },
    {
        "topic": "Kubernetes",
        "term": "Node",
        "meaning": "One computer in the cluster. It can be a real machine or a virtual one.",
        "like": "One worker on the team.",
        "example": "kubectl get nodes lists the computers in your cluster.",
    },
    {
        "topic": "Kubernetes",
        "term": "Pod",
        "meaning": "The smallest thing Kubernetes runs. It usually holds one container.",
        "like": "A pea pod: the pod is the wrapper, and the container is the pea inside.",
        "example": "kubectl get pods lists the pods that are running.",
    },
    {
        "topic": "Kubernetes",
        "term": "Kubernetes Deployment",
        "meaning": "An instruction that says how many copies of your app should run. Kubernetes keeps that number running.",
        "like": "Telling a shop manager to always keep three tills open.",
        "example": "You ask for 3 copies. One stops, so Kubernetes starts another.",
    },

    # ---------- Monitoring and security ----------
    {
        "topic": "Monitoring and security",
        "term": "Monitoring",
        "meaning": "Watching your app and servers all the time, so you find problems early.",
        "like": "The dashboard in a car: speed, fuel and warning lights.",
        "example": "A chart shows that the server's disk is 90% full.",
    },
    {
        "topic": "Monitoring and security",
        "term": "Logs",
        "meaning": "Notes that an app writes about what it is doing, line by line, with the time.",
        "like": "A ship captain's diary.",
        "example": "docker logs my-app shows the notes written by the container my-app.",
    },
    {
        "topic": "Monitoring and security",
        "term": "Alert",
        "meaning": "A message sent to a person when something needs attention.",
        "like": "A smoke alarm.",
        "example": "You get a text message because the website has been down for 2 minutes.",
    },
    {
        "topic": "Monitoring and security",
        "term": "Secret",
        "meaning": "Private information an app needs, such as a password or an API key. Never save it in your code or in Git.",
        "like": "Your house key: you don't tape it to the front door.",
        "example": "Store a password in a tool such as AWS Secrets Manager, and let the app read it from there.",
    },
    {
        "topic": "Monitoring and security",
        "term": "Least privilege",
        "meaning": "Give each person or app only the access it needs for its job, and nothing more.",
        "like": "A hotel key card that opens your room, not every room.",
        "example": "An app that only reads files is not allowed to delete them.",
    },
    {
        "topic": "Monitoring and security",
        "term": "DevSecOps",
        "meaning": "Building security into every step of making software, instead of checking it only at the end.",
        "like": "Fitting locks while you build the house, not after a burglary.",
        "example": "The pipeline scans every new Docker image for known weaknesses before it is released.",
    },
]


# How the page looks. Change the three colours at the top to make it your own.
PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DevOps Flash Cards</title>
<style>
  :root { --front: #1c3faa; --back: #ffd95a; --dark: #13204a; }
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; padding: 24px 16px;
    display: flex; flex-direction: column; justify-content: center; align-items: center;
    background: #fbe3cf; color: var(--dark);
    font: 17px/1.5 "Segoe UI", system-ui, sans-serif;
  }
  .scene { position: fixed; inset: 0; width: 100%; height: 100%; z-index: -1; }
  header, main { width: 100%; max-width: 640px; }
  header { display: flex; justify-content: space-between; gap: 16px; margin-bottom: 14px; }
  h1, header p { margin: 0; font-size: 17px; font-weight: 600; white-space: nowrap; }

  /* The card. It turns over and changes colour when it is opened. */
  details { position: relative; min-height: 440px; border-radius: 16px; box-shadow: 0 12px 32px rgba(19, 32, 74, .28); background: var(--front); color: #fff; }
  details[open] { background: var(--back); color: var(--dark); animation: flip .35s ease-out; }
  @keyframes flip { from { transform: perspective(1200px) rotateY(90deg); } }

  summary { min-height: 440px; padding: 40px; border-radius: 16px; list-style: none; cursor: pointer; }
  summary::-webkit-details-marker { display: none; }
  details[open] summary { min-height: 0; padding-bottom: 0; }
  .topic { display: block; margin-bottom: 8px; font-weight: 600; }
  h2 { margin: 0; font-size: 44px; font-weight: 700; line-height: 1.1; letter-spacing: -.02em; }
  .back { padding: 14px 40px 122px; }
  .back p { margin: 0 0 16px; }
  .back .meaning { font-size: 21px; line-height: 1.4; }
  .back strong { display: block; }

  .flip, .actions { position: absolute; left: 40px; bottom: 40px; }
  .actions { right: 40px; display: flex; gap: 12px; }
  details[open] .flip { display: none; }
  form { margin: 0; }
  .button {
    display: inline-block; padding: 11px 22px; border: 2px solid currentColor; border-radius: 10px;
    background: none; color: inherit; font: inherit; font-weight: 600; white-space: nowrap;
    text-decoration: none; cursor: pointer;
  }
  .flip { background: #fff; border-color: #fff; color: var(--front); }
  .main-action { background: var(--dark); border-color: var(--dark); color: #fff; }
  .button:hover, summary:hover .flip { text-decoration: underline; text-underline-offset: 4px; }
  :focus-visible { outline: 3px solid var(--dark); outline-offset: 4px; }

  /* Small phones */
  @media (max-width: 480px) {
    summary { padding: 28px 24px; }
    h2 { font-size: 34px; }
    .back { padding: 12px 24px 100px; }
    .back .meaning { font-size: 19px; }
    .flip, .actions { left: 24px; bottom: 28px; }
    .actions { right: 24px; gap: 8px; }
    .actions .button { padding: 11px 12px; }
  }
  @media (prefers-reduced-motion: reduce) { details[open] { animation: none; } }
</style>
</head>
<body>
<svg class="scene" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
  <defs>
    <g id="box"><rect width="126" height="48" rx="2"/><path d="M14 6v36M28 6v36M42 6v36M56 6v36M70 6v36M84 6v36M98 6v36M112 6v36" stroke="#000" stroke-opacity=".16" stroke-width="4"/></g>
    <g id="crane" fill="none" stroke="#3b4a63" stroke-width="9"><path d="M0 460V60M90 460V60M0 160H90M0 300H90M0 460L90 300M0 300L90 160M-110 60H330M45 0V60M45 0L330 60M45 0L-110 60"/><path d="M215 60V190" stroke-width="4"/></g>
  </defs>
  <rect width="1600" height="900" fill="#fbe3cf"/>
  <circle cx="800" cy="560" r="400" fill="#f9cfae"/>
  <circle cx="800" cy="560" r="270" fill="#f5b48c"/>
  <path d="M0 640L150 575L330 625L520 560L700 620L900 570L1080 625L1290 555L1450 610L1600 570V760H0Z" fill="#c98f8a"/>
  <rect y="640" width="1600" height="260" fill="#2f6f86"/>
   <use href="#crane" x="150" y="390"/>
  <use href="#crane" transform="translate(1450 390) scale(-1 1)"/>
  <use href="#box" x="302" y="582" fill="#d2553c"/>
  <use href="#box" x="1172" y="582" fill="#2b8a80"/>
  <rect y="852" width="1600" height="48" fill="#27344a"/>
    <use href="#box" x="-24" y="804" fill="#e9a23b"/><use href="#box" x="-30" y="754" fill="#8c3b4a"/><use href="#box" x="-24" y="704" fill="#f3ead9"/>
    <use href="#box" x="-30" y="654" fill="#2b8a80"/><use href="#box" x="-30" y="604" fill="#f3ead9"/><use href="#box" x="-30" y="554" fill="#8c3b4a"/>
    <use href="#box" x="100" y="804" fill="#d2553c"/><use href="#box" x="100" y="754" fill="#e9a23b"/><use href="#box" x="106" y="704" fill="#d2553c"/>
    <use href="#box" x="106" y="654" fill="#2b8a80"/><use href="#box" x="100" y="604" fill="#8c3b4a"/><use href="#box" x="236" y="804" fill="#f3ead9"/>
    <use href="#box" x="236" y="754" fill="#2b8a80"/><use href="#box" x="236" y="704" fill="#d2553c"/><use href="#box" x="360" y="804" fill="#2b8a80"/>
    <use href="#box" x="360" y="754" fill="#d2553c"/><use href="#box" x="496" y="804" fill="#24406f"/><use href="#box" x="980" y="804" fill="#d2553c"/>
    <use href="#box" x="1110" y="804" fill="#e9a23b"/><use href="#box" x="1110" y="754" fill="#f3ead9"/><use href="#box" x="1240" y="804" fill="#8c3b4a"/>
    <use href="#box" x="1240" y="754" fill="#24406f"/><use href="#box" x="1246" y="704" fill="#d2553c"/><use href="#box" x="1240" y="654" fill="#2b8a80"/>
    <use href="#box" x="1370" y="804" fill="#e9a23b"/><use href="#box" x="1370" y="754" fill="#f3ead9"/><use href="#box" x="1370" y="704" fill="#24406f"/>
    <use href="#box" x="1376" y="654" fill="#2b8a80"/><use href="#box" x="1370" y="604" fill="#e9a23b"/><use href="#box" x="1506" y="804" fill="#d2553c"/>
    <use href="#box" x="1500" y="754" fill="#2b8a80"/><use href="#box" x="1500" y="704" fill="#d2553c"/><use href="#box" x="1500" y="654" fill="#8c3b4a"/>
    <use href="#box" x="1506" y="604" fill="#d2553c"/><use href="#box" x="1500" y="554" fill="#2b8a80"/>
</svg>
<header>
  <h1>DevOps Flash Cards</h1>
  <p>{{ count }} learned</p>
</header>
<main>
  <details>
    <summary>
      <span class="topic">{{ card.topic }}</span>
      <h2>{{ card.term }}</h2>
      <span class="button flip">Show meaning</span>
    </summary>
    <div class="back">
      <p class="meaning">{{ card.meaning }}</p>
      <p><strong>Think of it like this</strong>{{ card.like }}</p>
      <p><strong>Example</strong>{{ card.example }}</p>
    </div>
    <div class="actions">
      <form method="post" action="{{ url_for('learned', last=card.term) }}">
        <button class="button main-action">I learned this</button>
      </form>
      <a class="button" href="{{ url_for('home', last=card.term) }}">Next card</a>
    </div>
  </details>
</main>
</body>
</html>
"""


# The home page: show one random card, but never the same one twice in a row.
@app.route("/")
def home():
    last = request.args.get("last")
    card = random.choice([card for card in CARDS if card["term"] != last])
    count = database.get("learned") or 0
    return render_template_string(PAGE, card=card, count=count)


# The button: add 1 to the saved count, then show another card.
@app.route("/learned", methods=["POST"])
def learned():
    database.incr("learned")
    return redirect(url_for("home", last=request.args.get("last")))


app.run(host="0.0.0.0", port=8000)
