<p align="center">
  <img src="assets/header.svg" width="100%" alt="Răzvan Rădulescu: Computer Engineering at POLITEHNICA Bucharest" />
</p>

<p align="center">
  <a href="https://algomate.ro"><img src="https://img.shields.io/badge/AlgoMate-creator_%26_tutor-FF4D1F?style=for-the-badge&labelColor=0B0D12" alt="AlgoMate: creator and tutor" /></a>
  <a href="https://vortexml.ro"><img src="https://img.shields.io/badge/VortexML-1st_prize_·_SSS_2026-FF6A2B?style=for-the-badge&labelColor=0B0D12" alt="VortexML: 1st prize at SSS 2026" /></a>
  <br/>
  <img src="https://img.shields.io/badge/HackITAll_2026-SAP_round_winner-FFA640?style=for-the-badge&labelColor=0B0D12" alt="HackITAll 2026: SAP round winner, 1st place" />
  <img src="https://img.shields.io/badge/Cloudflight_2026-6th_worldwide-FFC24B?style=for-the-badge&labelColor=0B0D12" alt="Cloudflight Coding Contest 2026: 6th worldwide" />
</p>

### `~/about`

First-year Computer Engineering student at **POLITEHNICA Bucharest (UNSTPB)**, Faculty of Engineering in Foreign Languages. I'm mostly into **software engineering and software architecture**, and I also spend time on cybersecurity, networking, machine learning and devops. Outside of class I teach: I tutor high-school students for the Romanian Baccalaureate and put the material online for free. All of it runs on a server in my home.

<p align="center">
  <img src="assets/neofetch.svg" width="100%" alt="Terminal-style card: Proxmox homelab status, languages, stack and GitHub numbers" />
</p>

<img src="assets/divider.svg" width="100%" alt="" />

### `~/infra`

AlgoMate is self-hosted: Proxmox on a machine at home, with the sites in an Ubuntu VM. VortexML is a separate stack I built with a colleague. Here is how the pieces fit:

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {
  'fontFamily': 'JetBrains Mono, Consolas, monospace', 'fontSize': '14px',
  'primaryColor': '#151922', 'primaryTextColor': '#E6E8EE', 'primaryBorderColor': '#FF6A2B',
  'lineColor': '#FF8A3D', 'secondaryColor': '#151922', 'tertiaryColor': '#0F1218',
  'clusterBkg': '#0F1218', 'clusterBorder': '#FFA640', 'edgeLabelBackground': '#0B0D12',
  'titleColor': '#FFC24B'
}}}%%
flowchart LR
  students(["high-school students<br/>BAC maths · C/C++"])
  makers(["anyone with a<br/>table of data"])

  subgraph home["home server · Proxmox VE"]
    subgraph vm["Ubuntu VM"]
      site["algomate.ro<br/>9 study guides · ~600 pages"]
      lab["laborator.algomate.ro<br/>exercises + mock exams"]
      py["python.algomate.ro<br/>Python in the browser"]
    end
  end

  subgraph vx["VortexML · 1st prize, SSS 2026"]
    ui["React + TypeScript<br/>no-code training UI"] --> api["Flask API"]
    api --> llm["LLM advisor<br/>architecture + hyperparameters"]
    api --> torch["PyTorch trainer"]
    api --> db[("PostgreSQL")]
  end

  students --> site & lab & py
  makers --> ui
```

<p align="center">
  <a href="https://algomate.ro"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fproxy76%2Fproxy76%2Fmain%2Fstatus%2Falgomate.json&style=flat-square" alt="algomate.ro status" /></a>
  <a href="https://laborator.algomate.ro"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fproxy76%2Fproxy76%2Fmain%2Fstatus%2Flaborator.json&style=flat-square" alt="laborator.algomate.ro status" /></a>
  <a href="https://python.algomate.ro"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fproxy76%2Fproxy76%2Fmain%2Fstatus%2Fpython.json&style=flat-square" alt="python.algomate.ro status" /></a>
  <a href="https://vortexml.ro"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fproxy76%2Fproxy76%2Fmain%2Fstatus%2Fvortexml.json&style=flat-square" alt="vortexml.ro status" /></a>
</p>

<img src="assets/divider.svg" width="100%" alt="" />

### `~/projects`

<table>
<tr>
<td width="50%" valign="top">

#### [VortexML](https://vortexml.ro)
Train neural networks on tabular data without writing code. Upload a table, an LLM helps pick the architecture and hyperparameters, and you watch it train. Built with a colleague for the 2026 Scientific Student Session at POLITEHNICA, where it **won first prize**.

`React` `TypeScript` `Flask` `PyTorch` `PostgreSQL`
<br/>[site](https://vortexml.ro) · [code](https://github.com/Scientific-Communication-Session/vortexml)

</td>
<td width="50%" valign="top">

#### [AlgoMate](https://algomate.ro)
Free material for the Romanian Baccalaureate (Maths and C/C++), written for the students I tutor:
- [laborator](https://laborator.algomate.ro): generated exercises and mock exams, with hints and checked answers
- [python](https://python.algomate.ro): a Python editor that runs in the browser, nothing to install
- 9 study guides, about 600 pages

`Proxmox` `Ubuntu` `self-hosted`

</td>
</tr>
</table>

**Older:** GlobeTales (travel app, React + Django) · SafetyBuddy (Spring Boot microservices for a pedestrian safety app) · two seasons of Java robot code for my FIRST Tech Challenge team, **Team Undefined**.

<img src="assets/divider.svg" width="100%" alt="" />

### `~/now`

<table>
<tr>
<td width="50%" valign="top">

**Latest on the [AlgoMate blog](https://algomate.ro/blog)** <sub>(in Romanian)</sub>

<!-- algomate:start -->
- [Cum se calculează media la BAC 2027: nota minimă, media 6 și regulile noi de corectare](https://algomate.ro/blog/cum-se-calculeaza-media-la-bac-2027) <sub>2026-12-02</sub>
- [Simulare BAC și Evaluare Națională 2027: date, ce contează și cum o folosești](https://algomate.ro/blog/simulare-bac-evaluare-nationala-2027) <sub>2026-11-25</sub>
- [Model Evaluare Națională 2027 Matematică, rezolvat: toate cele 18 cerințe](https://algomate.ro/blog/model-evaluare-nationala-2027-matematica-rezolvat) <sub>2026-11-18</sub>
- [Model subiect BAC 2027 Informatică C++ (mate-info), rezolvat integral, cu barem](https://algomate.ro/blog/model-subiect-bac-2027-informatica-cpp-rezolvat) <sub>2026-11-11</sub>
<!-- algomate:end -->

</td>
<td width="50%" valign="top">

**Recently pushed**

<!-- recent:start -->
- [**physics2-lab-multitool**](https://github.com/proxy76/physics2-lab-multitool) · Physics 2 lab companion PWA (Experiments 5, 6, 7, 3, 4)… <sub>2026-11-23</sub>
- [**cognia**](https://github.com/proxy76/cognia) <sub>2026-04-05</sub>
- [**physics-lab2**](https://github.com/proxy76/physics-lab2) <sub>2026-03-25</sub>
- [**ml-racing-cars**](https://github.com/proxy76/ml-racing-cars) <sub>2026-03-12</sub>
<!-- recent:end -->

</td>
</tr>
</table>

<sub>The terminal card, the status badges and both columns are rebuilt by a GitHub Action.</sub>

<img src="assets/divider.svg" width="100%" alt="" />

### `~/awards`

| Year | Competition | Result |
|:---:|---|---|
| 2026 | HackITAll · SAP round (December 6) | **1st place**, winner |
| 2026 | Cloudflight Coding Contest · Data Science / AI | **6th worldwide**, 2nd on-site |
| 2026 | Scientific Student Session · POLITEHNICA Bucharest | **1st prize** (VortexML) |
| 2025 | Innovation and Digital Creation Olympiad · national stage | **Bronze medal** |
| 2025 | Cybersecurity Olympiad · district stage | **1st place** |

### `~/contact`

<p align="center">
  <a href="https://www.linkedin.com/in/r%C4%83zvan-alexandru-r%C4%83dulescu-605b2a284/"><img src="https://img.shields.io/badge/LinkedIn-0B0D12?style=for-the-badge&logo=linkedin&logoColor=FF8A3D" alt="LinkedIn" /></a>
  <a href="mailto:proxy.razvan@gmail.com"><img src="https://img.shields.io/badge/proxy.razvan%40gmail.com-0B0D12?style=for-the-badge&logo=gmail&logoColor=FF8A3D" alt="Email" /></a>
  <a href="https://algomate.ro"><img src="https://img.shields.io/badge/algomate.ro-0B0D12?style=for-the-badge&logo=googlechrome&logoColor=FF8A3D" alt="algomate.ro" /></a>
</p>

<img src="assets/divider.svg" width="100%" alt="" />
