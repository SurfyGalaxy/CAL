def main():
    from . import runtime
    e = runtime.computer("example.css")
    while True:
        e.step()

if __name__ == "__main__":
    main()