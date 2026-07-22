console.log("Campus Event Management Loaded");

const video = document.getElementById("preview");

if (video) {

    const scanner = new Instascan.Scanner({
        video: video
    });

    scanner.addListener("scan", function(content) {

        try {

            const data = JSON.parse(content);

            fetch("/mark-attendance/", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": document.querySelector("[name=csrfmiddlewaretoken]").value
                },

                body: JSON.stringify({
                    username: data.username,
                    event_id: data.event_id
                })

            })
            .then(response => response.json())
            .then(result => {

                alert(result.message);

                location.reload();

            });

        }

        catch(err) {

            alert("Invalid QR Code");

        }

    });

    Instascan.Camera.getCameras().then(function(cameras){

        if(cameras.length>0){

            scanner.start(cameras[0]);

        }

        else{

            alert("No camera found");

        }

    });

}