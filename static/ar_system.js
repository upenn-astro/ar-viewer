// Welcome Screen Dismissal System
const welcomeModal = document.querySelector('#welcome-modal');
const startBtn = document.querySelector('#start-btn');

if (startBtn && welcomeModal) {
    startBtn.addEventListener('click', () => {
        welcomeModal.style.opacity = '0';
        welcomeModal.style.visibility = 'hidden';
    });
}

const popup = document.querySelector('#popup-text'); // Uses JavaScript's "Search Engine" to look for an HTML tag with the ID "popup-text"
const title = document.querySelector('#popup-title');
const desc = document.querySelector('#popup-desc');
const popupImg = document.querySelector('#popup-img');
const popupCaption = document.querySelector('#popup-caption');
const scrollContainer = document.querySelector('#popup-scroll-container');

// "." tells the JavaScript engine to look for an element with the class "findable"
// "forEach" loops through each element with the class "findable"
// target => creates a temporary variable named "target" to represent the specific HTML block the loop is currently processing
// Tracks which target is the "current" one so a slow/late image load from a
// previously-viewed target can never overwrite what's currently on screen.
let activeLoadToken = 0;

document.querySelectorAll('.findable').forEach(target => { 
    
    // What happens when the camera finds the image
    // .addEventListener adds a "sensor" to the current target
    // "targetFound" is the signal that broadcasts when the camera finds the image
    
    target.addEventListener("targetFound", () => {
        console.log("targetFound:", target.dataset.title, "| img:", target.dataset.img);
        if (scrollContainer) scrollContainer.scrollTop = 0;

        // Give this image request a unique "ticket number."
        // If an older image finishes loading late (due to camera movement), 
        // it will see its ticket is out of date and won't overwrite the new picture.
        const myToken = ++activeLoadToken;

        // Hide the image visually instead of clearing its web link (src = "").
        // Clearing the link makes the browser make wasteful background requests,
        // which can clog up the app and freeze image loads when targets switch fast.
        popupImg.style.display = "none";
        popupCaption.style.display = "none";

        // Sets the title and description
        title.innerText = target.dataset.title;
        desc.innerText = target.dataset.desc;
        
        // Image Controller
        // If the target has an image path that's not empty, load it and show the image
        if (target.dataset.img && target.dataset.img !== "") {
            const hasCaption = target.dataset.caption && target.dataset.caption !== "";
            if (hasCaption) {
                popupCaption.innerText = target.dataset.caption;
            }

            popupImg.onload = () => {
                if (myToken !== activeLoadToken) return;
                popupImg.style.display = "block";
                popupCaption.style.display = hasCaption ? "block" : "none";
            };

            popupImg.onerror = () => {
                if (myToken !== activeLoadToken) return;
                console.warn("Image failed to load, retrying:", target.dataset.img);
                const retryUrl = target.dataset.img +
                    (target.dataset.img.includes('?') ? '&' : '?') + '_retry=' + Date.now();
                popupImg.onerror = () => {
                    if (myToken !== activeLoadToken) return;
                    console.error("Image retry also failed:", target.dataset.img);
                    popupImg.style.display = "none";
                    popupCaption.style.display = "none";
                };
                popupImg.src = retryUrl;
            };

            popupImg.src = target.dataset.img;
        } else {
            popupImg.onload = null;
            popupImg.onerror = null;
            popupImg.removeAttribute("src");
            popupImg.style.display = "none";
            popupCaption.style.display = "none";
        }
        
        popup.classList.remove("hide");
        popup.classList.add("show");
    });
    
    target.addEventListener("targetLost", () => {
        popup.classList.remove("show");
        popup.classList.add("hide");
    });
});