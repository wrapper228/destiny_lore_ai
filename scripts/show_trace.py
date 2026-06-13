from destiny_agent.cli.main import main
import sys

if __name__ == "__main__":
    raise SystemExit(main(["show-trace", *sys.argv[1:]]))
