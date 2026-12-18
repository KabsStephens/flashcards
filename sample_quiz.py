"""A built-in quiz so anyone can try study mode without an API key."""

TITLE = "Sample quiz: How the web works"

CARDS = [
    {
        "question": "What does HTML stand for?",
        "answer": "HyperText Markup Language",
        "wrong_answers": ["High Transfer Markup Language", "HyperText Machine Language", "Home Tool Markup Language"],
        "explanation": "HTML is the markup language that gives a web page its structure.",
    },
    {
        "question": "Which language is mainly used to style a web page?",
        "answer": "CSS",
        "wrong_answers": ["HTML", "SQL", "Python"],
        "explanation": "CSS (Cascading Style Sheets) controls colours, fonts, spacing and layout.",
    },
    {
        "question": "What does HTTP status code 404 mean?",
        "answer": "The page was not found",
        "wrong_answers": ["The server crashed", "You are not logged in", "The page moved permanently"],
        "explanation": "404 means the server couldn't find anything at the requested address.",
    },
    {
        "question": "What does DNS do?",
        "answer": "Turns domain names into IP addresses",
        "wrong_answers": ["Encrypts data sent to a website", "Stores a website's files", "Speeds up slow web pages"],
        "explanation": "DNS works like a phone book, finding the server address for a name like example.com.",
    },
    {
        "question": "Which HTML element is best for a site's main navigation links?",
        "answer": "<nav>",
        "wrong_answers": ["<div>", "<menu-bar>", "<links>"],
        "explanation": "<nav> is the semantic element for a block of navigation links.",
    },
    {
        "question": "Why should every image have alt text?",
        "answer": "Screen readers read it to people who can't see the image",
        "wrong_answers": ["It makes the image load faster", "It shows a caption under the image", "It stops people copying the image"],
        "explanation": "Alt text describes the image for blind users, and shows if the image fails to load.",
    },
    {
        "question": "In CSS Flexbox, which property puts space between items along the main axis?",
        "answer": "justify-content",
        "wrong_answers": ["align-items", "flex-wrap", "text-align"],
        "explanation": "justify-content spaces items along the main axis; align-items works on the cross axis.",
    },
    {
        "question": "What is a CSS media query mostly used for?",
        "answer": "Changing the layout for different screen sizes",
        "wrong_answers": ["Loading videos on a page", "Searching a page for text", "Connecting CSS to a database"],
        "explanation": "Media queries apply styles only when a condition is true, such as a narrow phone screen.",
    },
    {
        "question": "Where does localStorage keep its data?",
        "answer": "In the visitor's own browser",
        "wrong_answers": ["On the website's server", "In the website's database", "In the visitor's email account"],
        "explanation": "localStorage saves small bits of data in the browser, which is how this site remembers your theme.",
    },
    {
        "question": "What does the 'S' in HTTPS add?",
        "answer": "Encryption between the browser and the server",
        "wrong_answers": ["Faster page loading", "Search engine ranking", "Support for videos"],
        "explanation": "HTTPS encrypts traffic so others on the network can't read or change it.",
    },
]
