
// Gets the HTML elements and save as variables so I can control them with JavaScript
const popupContainer = document.querySelector('#popup-text');
const popupTitle = document.querySelector('#popup-title');
const popupDesc = document.querySelector('#popup-desc');

// Creates a function that accepts variables
function setupTargetTracker(targetElement, titleText, descText) {
    
    targetElement.addEventListener("targetFound", () => {
        popupTitle.innerText = titleText;
        popupDesc.innerText = descText;
        popupContainer.classList.add("show");
    });
    
    targetElement.addEventListener("targetLost", () => {
        popupContainer.classList.remove("show");
    });
}
 // Gets the specific AR element from the HTML
const OrionNebula = document.querySelector('#orion-nebula');
const OrionNebulaDesc = 
'Located 1,344 light-years away, the Orion Nebula is an active molecular cloud where thousands of new stars are being born. The heat and light of this nebula are powered by four tightly grouped stars at the center known as the Trapezium Cluster. The stars emit large amounts of  ultraviolet radiation which ionizes the surrounding hydrogen gas, causing the gas to glow. '

const MilkyWay = document.querySelector('#milky-way');

const RosetteNebula = document.querySelector('#rosette-nebula');
const NGC4261 = document.querySelector('#ngc4261');
const CAC = document.querySelector('#cac');
const IRAS07024 = document.querySelector('#iras07024');
const NGC2170 = document.querySelector('#ngc2170');
const NGC2174 = document.querySelector('#ngc2174');
const LBN867 = document.querySelector('#lbn867');

// Calls the function and passes in the AR element and the text to display
setupTargetTracker(OrionNebula, "Orion Nebula", OrionNebulaDesc);
setupTargetTracker(MilkyWay, "Milky Way", "Description Coming Soon");
setupTargetTracker(RosetteNebula, "Rosette Nebula", "Description Coming Soon");
setupTargetTracker(NGC4261, "NGC 4261", "Description Coming Soon");
setupTargetTracker(CAC, "CAC", "Description Coming Soon");
setupTargetTracker(IRAS07024, "IRAS 07024", "Description Coming Soon");
setupTargetTracker(NGC2170, "NGC 2170", "Description Coming Soon");
setupTargetTracker(NGC2174, "NGC 2174", "Description Coming Soon");
setupTargetTracker(LBN867, "LBN 867", "Description Coming Soon");
