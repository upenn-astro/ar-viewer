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

        // This load "claims" the popup image element. Any onload/onerror from an
        // older, still-in-flight request will see a mismatched token and bail out
        // instead of clobbering the image we're about to show.
        const myToken = ++activeLoadToken;

        // Hide image/caption without touching .src — assigning "" to an <img> src
        // actually triggers a spurious request for the current page URL, which
        // under rapid target switching (AR tracking jitter) can pile up
        // cancelled/pending requests and cause a later image to silently fail
        // to load until the page is reloaded.
        popupImg.style.display = "none";
        popupCaption.style.display = "none";

        // Sets the title and description
        title.innerText = target.dataset.title;
        desc.innerText = target.dataset.desc;
        
        // Image Controller
        // If the target has an image path that's not empty, load it and show the image
        if (target.dataset.img && target.dataset.img !== "") {
            popupImg.onload = () => {
                if (myToken !== activeLoadToken) return; // stale — a newer target is active
                popupImg.style.display = "block";
            };

            popupImg.onerror = () => {
                if (myToken !== activeLoadToken) return; // stale — don't bother retrying
                console.warn("Image failed to load, retrying:", target.dataset.img);
                // Cache-bust and retry once. This recovers cases where the request
                // was dropped/aborted rather than genuinely 404ing.
                const retryUrl = target.dataset.img +
                    (target.dataset.img.includes('?') ? '&' : '?') + '_retry=' + Date.now();
                popupImg.onerror = () => {
                    if (myToken !== activeLoadToken) return;
                    console.error("Image retry also failed:", target.dataset.img);
                    popupImg.style.display = "none";
                };
                popupImg.src = retryUrl;
            };

            popupImg.src = target.dataset.img;
            
            // Caption Controller
            // If there's a caption, show it. Otherwise, hide it.
            if (target.dataset.caption && target.dataset.caption !== "") {
                popupCaption.innerText = target.dataset.caption;
                popupCaption.style.display = "block";
            } else {
                popupCaption.style.display = "none";
            }
        // If there's no image, hide both the image and caption.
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