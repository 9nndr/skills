// {{BINARY}} entry point. All behaviour lives in cmd/ as Cobra commands.
package main

import "{{MODULE}}/cmd"

func main() {
	cmd.Execute()
}
