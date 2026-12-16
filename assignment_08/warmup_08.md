# Assignment 8 Warmup - Broudy Negron

## Part 1 - Cloud Concepts

### Q1: What is the core economic model of cloud computing, and how does it differ from owning your own servers?

The core economic model  of cloud computing is renting the resources needed and letting someone else maintain them rather than you owning them and have to build it all from scratch. Furthermore, you only have to worry about pay-as-you-go with cloud computing, instead of constant upkeep costs, even when not in use.

### Q2.1: What is the difference between vertical scaling and horizontal scaling? Give a concrete example of when you might choose each?

Vertical scaling is when you improve performance by improving the machine, while horizontal scaling is when you improve performance by adding more machines. For example, you might want to vertically scale if the process you use becomes more demanding and takes too long. Conversely, you might want to horizontally scale if you want to add redundancy and ensure more uptime.

### Q2.2: Then, for the three scenarios below, write one sentence saying which type of scaling applies and why.

* A web app that normally handles 1,000 users per day suddenly needs to handle 100,000 after a viral product launch.

Horizontal Scaling. You can split the load of users across multiple servers.

* A data scientist's model training job is running too slowly, and they want a machine with a faster GPU and more RAM.

Vertical Scaling: Improving the components of one device is the definition of vertical scaling.

* A data pipeline that processes 10 files per run now needs to process 10,000 files per run, and the work can be split across machines.

Horizontal Scaling: Since the work can be spliot across machines, this is exactly what horizontal scaling does.

### Q3.1: Before writing your definitions, classify each item in the list below as IassS, PaaS, Saas, or BaaS. One sentence of reasoning is enough for each.

| Item | Classification | Reason|
| --- | --- | --- |
| Gmail | SaaS | Already complete and ready-to-run software that is used in your browser. |
| Azure Virtual Machines | IaaS | You rent and setup up virtual machines essentially from scratch, only not having to worry about the hardware itself. |
| AWS S3 | IaaS | Similar as above, but for storage instead. |
| GitHub Codespaces | PaaS | Everything is already configured, you just have to worry about programming it. |
| Snowflake | SaaS | Comes with predefined pieces that are optimized for users to use in their cloudp infrastructure.  |
| Supabase | BaaS | Sets up a PostgreSQL with authentication and cloud functions already included. |

### Q3.2: Now describe IaaS, PaaS, and SaaS in your own words. For each, give one exmaple (from the lesson or the list above) and describe what you, as the developer, are responsible for managing.

* IaaS: User manages all aspects, such as OS, software, configuration, and secuirty updates. Examples include AWS EC2, Google COmpute Engine, and Azure Virtual Machines.
* PaaS: The provider manages the infrastructure, but the user brings and maintains the code. Examples include Azure App Service, AWS Elastic Beanstalk, and Google App Engine.
* Saas: Ready-to-go software that is maintained by someone else. Examples include Gmail, Dropbox, and Google Docs.

### Q4: What is a managed data platform like Databricks or Snowflake, and how does it differ from using a cloud provider like AWS or GCP directly? What do you gain, and what do you give up?

Managed data platforms are built on top of the cloud providers, allowing you to use easy-to-use resources that are efficient and optimized. You gain efficieny, speed, and optimization but you lose the flexibility and potentially higher costs.

### Q5: The lesson describes a situation where the cloud is probably not the right choice. What is that situation?

The lesson mentions that if the entire dataset can fitr comfortably on a single machine and doesn't require massive computing demands, then the cloud is probably not a good solution. Local processing would probably be faster and cheaper in this sitation. The lesson also mentions that this is the best approach when setting up initial prototypes.

<hr>
<br>

## Part 2 - Cloud Landscape

### Q1: Name the three hyperscalers. For each, write one sentence describing its primary stength and the type of organization most likely to use it.

Amazon Web Services (AWS) - The oldest and largest that has the broadest service catalog. Used by large enterprises, small startups, or even nonprofits with engineering staff.

Google Cloud Platform (GCP) - Strongest for data and machine learning. Used by companies that work with large-scale analytics or are getting into Machine Learning.

Microsoft Azure - Deeply integrated with Windows and existing Microsoft products. Used largely in enterprise and government settings.

### Q2: The lesson explains why this course switched from Microsoft Azure to Supabase. It gives three concrete reasons. Summarize each reason in your own words - one sentence for each. Then add your own reflection: what does this suggest about how you should evaluate a cloud tool when starting a new project?

The three reasons are as follows:
1. **Acces**: Microsoft Azure requires organizational provisioning, which makes it hard for students who join late or run into configuration problem to complete their work, as it can sometimes take days to fix. Supabase is self-provisioned.
2. **Pedagogical fit**: Supabase stores data in a database as rows and columns, which is much simpler to tranfer skills as opposed to Azure's opaque files.
3. **Pipeline coherence**: The pipeline students built has a raw and enriched zone, which are 2 tables with a relationship between them. Supabase makes it easier to inspect and debug between them.


This suggests that we should always observe what the easiest and best way to access what we need. Find out which skills we already know and understand, and see which provider best fits. It is much easier to continue with what you know that to completely start over and learn all over again.

### Q3: For Each of the four scenarios below, identify which service category from the taxonomy table applies (e.g., "object storage", "managed relational DB", "LLM API", "serverless compute") and name one specific provider or product that offers it.

1. You need to store 10 TB of image files and retireve them by filename from any machine.

Object Storage: AWS S3, GCP Cloud Storage, Azure Blob Storage, Supabase Storage.

2. You need to run an ML training job on a GPU for four hours, then shuit it down.

Compute: AWS EC2, GCP Compute Engine, Azure Virtual Machines.

3. You need to host a web API that automatically scales up when traffic spikes and scales down when it quiets.

Serverless Compute: AWS Lambda, GCP CLoud Functions, Azure Functions, Supabase Edge Functions.

4. You need to send structured data to a large language model and get a text response back.

LLM API: AWS Bedrock, GCP Vertex AI, Azure OpenAI

### Q4: The lesson says most projects don't use one provider for everything. Describe a simple data project of you own design (one or two sentences is fine) and sketch a plausible stack using services from at least two different providers or products from the taxonomy table. Then answer: is there a benefit to consolidating to one provider, and what would you give up if you did?

A simple AI Notes/Quiz project could use Azure's OpenAI to use an LLM to create quizzes from students notes and store them in a Supabase relational database. There is a benefit to consolidating to one provider, because you wouldn't have to worry so much about trying to integrate everything, as it's all on one platform already, making it easy to combine components together.
