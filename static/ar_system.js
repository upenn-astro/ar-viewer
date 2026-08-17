// Welcome Screen Dismissal System
const welcomeModal = document.querySelector('#welcome-modal');
const startBtn = document.querySelector('#start-btn');

if (startBtn && welcomeModal) {
    startBtn.addEventListener('click', () => { // When the "Start" button is clicked, hide the welcome modal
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
const pinBtn = document.querySelector('#pin-btn');

// Pin ("keep on screen") state.
// isPinned: whether the user has asked the description to stay up even when
//   the camera looks away.
// isTracking: whether a target is currently, actually in view right now.
// pinnedTarget: which specific target element the pin currently applies to.
//   Switching to a DIFFERENT target while pinned auto-unpins -- the user has
//   to press the button again if they want to lock the new one in place.
// currentTarget: whichever target most recently fired targetFound, so a pin
//   click knows which target to attach itself to.
let isPinned = false;
let isTracking = false;
let pinnedTarget = null;
let currentTarget = null;

function setPinned(value) {
    isPinned = value;
    pinBtn.classList.toggle('pinned', isPinned);
    pinBtn.setAttribute('aria-pressed', String(isPinned));
    if (!isPinned) pinnedTarget = null;
}

if (pinBtn) {
    pinBtn.addEventListener('click', () => {
        if (isPinned) {
            setPinned(false);
            if (!isTracking) {
                // Unpinned while no target is currently in view -- nothing else is
                // keeping the popup on screen, so hide it now instead of waiting
                // for an event that isn't coming.
                popup.classList.remove("show");
                popup.classList.add("hide");
            }
        } else {
            setPinned(true);
            pinnedTarget = currentTarget;
        }
    });
}

// Background-prefetch AND pre-decode every target's popup image as soon as
// the page loads, well before the user scans anything. Fetching the bytes
// alone isn't enough to eliminate the pop-in delay -- the browser still has
// to decode the image into a paintable bitmap the first time any <img>
// element actually displays it, which is the "split second" lag. Calling
// .decode() here forces that decode work to happen now, in the background,
// so it's already done by the time a target is scanned.
document.querySelectorAll('.findable').forEach(target => {
    const url = target.dataset.img;
    if (url && url !== "") {
        const prefetch = new Image();
        prefetch.src = url;
        prefetch.decode().catch(() => {}); // ignore failures here; the real load path below still retries
    }
});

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
        isTracking = true;

        if (isPinned && pinnedTarget !== target) {
            // Switched to a different target while pinned -- auto-unpin. The
            // user has to press the button again to lock this new one in place.
            setPinned(false);
        }
        currentTarget = target;

        // Give this image request a unique "ticket number."
        // If an older image finishes loading late (due to camera movement), 
        // it will see its ticket is out of date and won't overwrite the new picture.
        const myToken = ++activeLoadToken;

        // Hide the image visually instead of clearing its web link (src = "").
        // Clearing the link makes the browser make wasteful background requests,
        // which can clog up the app and freeze image loads when targets switch fast.
        popupImg.style.display = "none";
        popupImg.style.opacity = "0";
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

            const revealImage = () => {
                popupImg.style.display = "block";
                // Two-step opacity flip so the CSS transition actually has something
                // to animate from. Doing both changes in the same frame (display AND
                // opacity at once) skips the transition entirely -- this is what
                // turns the reveal into a smooth fade instead of an abrupt pop-in.
                popupImg.style.opacity = "0";
                void popupImg.offsetWidth; // forces the browser to register opacity:0 before we change it
                popupImg.style.opacity = "1";
                popupCaption.style.display = hasCaption ? "block" : "none";
            };

            const hideImage = () => {
                popupImg.style.display = "none";
                popupImg.style.opacity = "0";
                popupCaption.style.display = "none";
            };

            // Retries with increasing delay (not just once, immediately) since a
            // brief resource-contention hiccup (camera + CV processing competing
            // for bandwidth/CPU) can easily outlast a single instant retry.
            const MAX_ATTEMPTS = 3;
            const RETRY_DELAY_MS = 500;

            const attemptLoad = (url, attempt) => {
                popupImg.onload = () => {
                    if (myToken !== activeLoadToken) return;
                    revealImage();
                };
                popupImg.onerror = () => {
                    if (myToken !== activeLoadToken) return;
                    if (attempt < MAX_ATTEMPTS) {
                        console.warn(`Image failed to load (attempt ${attempt}/${MAX_ATTEMPTS}), retrying:`, target.dataset.img);
                        setTimeout(() => {
                            if (myToken !== activeLoadToken) return;
                            const retryUrl = target.dataset.img +
                                (target.dataset.img.includes('?') ? '&' : '?') + '_retry=' + Date.now();
                            attemptLoad(retryUrl, attempt + 1);
                        }, RETRY_DELAY_MS * attempt);
                    } else {
                        console.error(`Image failed to load after ${MAX_ATTEMPTS} attempts:`, target.dataset.img);
                        hideImage();
                    }
                };
                popupImg.src = url;
            };

            // dataset.img is a relative path ("/content/images/x.jpg"); popupImg.src
            // always reflects the browser's fully-resolved absolute URL, so resolve
            // both the same way before comparing.
            const resolvedUrl = new URL(target.dataset.img, window.location.href).href;

            if (popupImg.src === resolvedUrl && popupImg.complete && popupImg.naturalWidth > 0) {
                // This exact image is already loaded on this <img> element (e.g.
                // re-scanning a target seen earlier this session). Setting .src to an
                // unchanged value won't fire a new 'load' event, so reveal immediately
                // instead of waiting on an event that isn't coming.
                revealImage();
            } else {
                attemptLoad(target.dataset.img, 1);
            }
        } else {
            popupImg.onload = null;
            popupImg.onerror = null;
            popupImg.removeAttribute("src");
            popupImg.style.display = "none";
            popupImg.style.opacity = "0";
            popupCaption.style.display = "none";
        }
        
        popup.classList.remove("hide");
        popup.classList.add("show");
    });
    
    target.addEventListener("targetLost", () => {
        isTracking = false;
        if (isPinned) return; // keep the popup on screen -- the user asked to lock it in place
        popup.classList.remove("show");
        popup.classList.add("hide");
    });
});