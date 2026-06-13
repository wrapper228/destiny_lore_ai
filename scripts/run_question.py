from destiny_agent.cli.main import main
import sys

if __name__ == "__main__":
    raise SystemExit(main(["ask", *sys.argv[1:]]))
