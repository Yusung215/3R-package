# Final Project Reflection

## Shao Chien Chang (s1234560108-netizen)

### What You Learned

Before taking this course, my experience was mainly focused on statistical modeling, machine learning, and data analysis. I usually paid more attention to whether an analysis produced reasonable results than to how the code was organized, tested, and shared with others. Through this course, I learned how to develop a more reliable and maintainable data analysis workflow using Python packages, virtual environments, Git, pull requests, automated testing, CI, Docker, FastAPI, and Docker Compose.

In our final NBA Analytics project, my main contribution was strengthening the backend API integration tests. I added five test cases covering unknown query parameters, invalid parameter types, invalid minimum games values, unsupported ranking metrics, and duplicate player selection. These tests verified that invalid requests were properly rejected with HTTP 422 responses. After adding the tests, all 99 tests passed, with a unit test coverage of 81% and a Pylint score of 10/10. I also practiced the collaborative Git workflow by creating my own feature branch, submitting a pull request, and having my teammate review and merge it.

The most challenging problem I encountered was running our application on my Apple Silicon Mac. The released backend Docker image did not support ARM64, so I initially ran both containers using AMD64 emulation. However, the frontend encountered a QEMU segmentation fault. I eventually resolved the problem using a local Docker Compose override, allowing the backend to run under AMD64 emulation while the frontend ran natively on ARM64. Both services then worked successfully, and all six Season Overview statistics matched the expected results.

I also developed a clearer understanding of the three Rs. Repeatability means obtaining consistent results under the same conditions, such as running the same NBA analysis twice locally. Replicability means obtaining consistent results under slightly different conditions, such as comparing local execution with Docker execution. My successful Mac verification provided additional evidence of cross-environment consistency. Reproducibility involves obtaining consistent findings under substantially different conditions, such as independently implementing the same statistical analysis. Although we did not perform an independent implementation, I now understand the importance of distinguishing these three concepts.

### Your Plan for Applying It

I plan to apply what I learned in this course to my master's thesis, which focuses on causal inference and machine learning. Research in this area often involves multiple simulation settings, statistical models, and performance comparisons. Maintaining a reliable analysis workflow is especially important when experiments need to be repeated or verified by other researchers.

I plan to take the following three steps:

1. **Organize and manage my research code.** Within the next week, I will separate reusable simulation, estimation, and evaluation functions from individual experiment scripts. I will use Git for version control, document the dependencies, and maintain an isolated execution environment. This step will be successful when a selected experiment can be executed by following the documented instructions without manually reconstructing its environment.

2. **Introduce automated testing.** Within the next two weeks, I will develop tests for data generation, statistical calculations, and model evaluation. I will also test invalid inputs and use appropriate numerical tolerances when comparing derived results. The goal is to detect implementation errors before running large simulation experiments and to ensure that existing functionality remains correct after code changes.

3. **Establish a repeatable and shareable research workflow.** Within the next month, I will document experiment configurations, random seeds, package versions, and execution commands. I will select a representative experiment and compare its results across repeated local runs and an isolated execution environment, using Docker where appropriate. This step will be successful when the results agree under predefined comparison criteria and another researcher can follow the documented workflow.

Overall, this course helped me realize that a successful data analysis is not only about obtaining meaningful statistical results. It is also about making the entire process transparent, testable, maintainable, and verifiable by others.


## Yu-Sung, Chen (Yusung215)

### What You Learned

Before taking this course, my programming experience was mainly focused on statistical modeling, data analysis, and simulation studies. As a graduate student in statistics, I primarily used R and paid more attention to statistical methods and analytical results. I had relatively little experience in software development, automated testing, version control, and application deployment.

Through this course, I learned how to transform a data analysis program into a complete application. In our final NBA Player Performance Analytics project, I was responsible for developing the Python package, command-line interface, FastAPI backend, Streamlit frontend, and Docker Compose configuration. I also learned how to use Git branches, pull requests, code reviews, pytest, and GitHub Actions to manage code changes and maintain software quality. Our final backend test suite contained 99 passing tests, and the core NBA analysis module achieved 100% unit test coverage.

One of the challenges I encountered was connecting the frontend and backend containers. I learned that each Docker container has its own network environment, so localhost cannot be used to access another container. By using Docker networking, the backend service name, and the BACKEND_URL environment variable, I was able to establish communication between the two services. Docker Compose then allowed me to manage and start both containers with a single command.

This project also helped me develop a practical understanding of the three Rs. Repeatability means obtaining consistent results under the same conditions, which we demonstrated by running the command-line tool twice locally. Replicability means obtaining consistent results under slightly different conditions, which we demonstrated by comparing local execution with Docker execution. We performed these comparisons across all five backend analysis modes, resulting in 15 analysis executions and 10 successful equality comparisons.

Reproducibility involves obtaining consistent findings under substantially different conditions, potentially through independent implementations or experiments. Although our clean-clone verification was not an independent scientific reproducibility experiment, it demonstrated that the application could be rebuilt and executed from version-controlled sources. This experience helped me understand the importance of documenting data, code, dependencies, and analytical procedures.

### Your Plan for Applying It

I plan to apply the knowledge and practices learned in this course to my master's thesis research on Double Machine Learning (DML). My research involves statistical simulations, treatment effect estimation, and comparisons of estimator performance under different data-generating processes and machine learning methods. Since simulation results depend on experimental settings, random seeds, and software environments, establishing a reliable and reproducible research workflow is particularly important.

First, within the next two weeks, I plan to reorganize my existing R simulation code into separate modules for data generation, model estimation, simulation execution, and result summarization. I will use Git to manage code changes and document the experimental settings. This step will be considered successful when I can execute a complete simulation through a documented entry point without manually modifying multiple scripts.

Second, within the next month, I plan to introduce automated testing into my research workflow. I will develop tests to verify the data-generating processes, check the implementation of treatment effect estimators under controlled settings, and compare numerical results using predefined tolerances. I will also document random seeds and simulation parameters. This step will be considered successful when the main components of my simulation code pass automated tests before large-scale experiments are conducted.

Third, before completing the main simulation studies for my thesis, I plan to use renv to manage R package dependencies and Docker to establish a reproducible research environment. I will document the software versions, execution commands, and experimental configurations so that other researchers can run the same simulation procedures. This step will be considered successful when the simulations can be executed in a newly created environment and produce results that satisfy predefined numerical agreement rules.

Overall, this course changed my perspective on statistical research. Obtaining reasonable statistical results is important, but ensuring that the analytical process is reliable, transparent, maintainable, and reproducible is equally important. I hope to incorporate these practices into both my future research and professional work.
