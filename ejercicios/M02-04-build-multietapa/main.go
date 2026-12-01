// Servicio «saludos» mínimo en Go: solo la biblioteca estándar (net/http).
package main

import (
	"fmt"
	"log"
	"net/http"
)

func main() {
	// GET /saludo/{nombre} → saludo en texto plano
	http.HandleFunc("GET /saludo/{nombre}", func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprintf(w, "Hola, %s (desde Go)\n", r.PathValue("nombre"))
	})
	log.Println("Escuchando en :8000")
	log.Fatal(http.ListenAndServe(":8000", nil))
}
