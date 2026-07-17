// ----------------------------
// Auto-close flash messages
// ----------------------------

document.addEventListener("DOMContentLoaded", function () {

    setTimeout(function () {

        const alerts = document.querySelectorAll(".alert");

        alerts.forEach(function(alert){
            alert.style.display = "none";
        });

    },3000);

});


// ----------------------------
// Password confirmation
// ----------------------------

document.addEventListener("DOMContentLoaded", function(){

    const password=document.querySelector('input[name="password"]');
    const confirm=document.querySelector('input[name="confirmation"]');

    if(password && confirm){

        confirm.addEventListener("input",function(){

            if(password.value!==confirm.value){

                confirm.setCustomValidity("Passwords do not match");

            }
            else{

                confirm.setCustomValidity("");

            }

        });

    }

});


// ----------------------------
// Prayer Countdown
// (placeholder for later)
// ----------------------------

function startCountdown(seconds){

    const countdown=document.getElementById("countdown");

    if(!countdown) return;

    let remaining=seconds;

    const timer=setInterval(function(){

        const hrs=Math.floor(remaining/3600);
        const mins=Math.floor((remaining%3600)/60);
        const secs=remaining%60;

        countdown.textContent=
        `${hrs.toString().padStart(2,"0")}:`+
        `${mins.toString().padStart(2,"0")}:`+
        `${secs.toString().padStart(2,"0")}`;

        remaining--;

        if(remaining<0){

            clearInterval(timer);

            countdown.textContent="Prayer Time";

        }

    },1000);

}
