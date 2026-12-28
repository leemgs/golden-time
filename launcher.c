/**
 * @Author: Hyunjoon Lim, Cheolwhan Oh
 * @Date: Nov-17-2019
 * @Title: Launcher to start (1) apache web-server and (2) pir sensor program
 * @License: Star
 * @Prequisites: PHP web-application, Python PIR motion sensor application
 * @Description:
 * - How to compile: $ gcc -o launcher launcher.c
 * - How to run:     $ launcher
 */ 

#include <stdio.h>  // printf()
#include <stdlib.h> // system()
#include <sys/wait.h> // WIFEXITED(), WEXITSTATUS()

/* system() returns an encoded wait status, not the command's exit code. */
static int run_command(const char *command, const char *label)
{
    int status = system(command);

    if (status == -1) {
        fprintf(stderr, "[ERROR] %s: could not start the command.\n", label);
        return EXIT_FAILURE;
    }
    if (!WIFEXITED(status)) {
        fprintf(stderr, "[ERROR] %s: command terminated abnormally.\n", label);
        return EXIT_FAILURE;
    }
    if (WEXITSTATUS(status) != 0) {
        fprintf(stderr, "[ERROR] %s: command exited with status %d.\n",
                label, WEXITSTATUS(status));
        return EXIT_FAILURE;
    }
    return EXIT_SUCCESS;
}

int main(void)
{
    printf("Starting golden-time Launcher...\n");
    printf("Press CTRL+C if you want to stop.\n\n");

    printf("(1/2)[webapp] Starting Apache web-server...\n");
    if (run_command("sudo systemctl daemon-reload", "daemon-reload") != EXIT_SUCCESS)
        return EXIT_FAILURE;
    if (run_command("sudo systemctl restart apache2", "apache2") != EXIT_SUCCESS)
        return EXIT_FAILURE;
    printf("[webapp] Apache web-server is successfully started.\n");

    printf("(2/2)[sensor] Starting PIR sensor program...\n");
    if (run_command("/var/www/html/golden-time/sensor/detector.py", "pir sensor") != EXIT_SUCCESS)
        return EXIT_FAILURE;
    printf("[sensor] PIR sensor program exited successfully.\n");

    printf("Please visit http://localhost/ to use web-application.\n");
    return EXIT_SUCCESS;
}
