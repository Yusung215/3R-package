# 3R-package package

This is a package called 3R-package. You can use
[Github-flavored Markdown](https://guides.github.com/features/mastering-markdown/)
to write your content.

## Release v0.1.0

The Docker image is available on Docker Hub:

https://hub.docker.com/r/yusung215/package_3r

### Pull the Docker image

```bash
docker pull yusung215/package_3r:0.1.0
```

### Calculate the arithmetic mean

```bash
docker run --rm yusung215/package_3r:0.1.0 --mean "10,20,30,40,50"
```

Expected output:

```text
Mean: 30.0
```

### Check the package version

```bash
docker run --rm yusung215/package_3r:0.1.0 --version
```

### Display available commands

```bash
docker run --rm yusung215/package_3r:0.1.0 --help
```

### Release Information

- Package version: 0.1.0
- Git tag: v0.1.0
- Python version: 3.10
- Platform: linux/amd64
- Test coverage: 90%
- Unit tests: 11 passed
- All tests: 15 passed