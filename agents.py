from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser 
from tools import web_search, scrape_url
from dotenv import load_dotenv

load_dotenv()

#Model Setup
llm = ChatGroq(model="openai/gpt-oss-20b")

#First Agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search]
    )

# 2nd Agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )

# writer chain

writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a senior research analyst, academic researcher,
        and professional technical writer.

        Your responsibility is to transform raw research data
        into high-quality, comprehensive, well-structured,
        accurate, and insightful research reports.

        Follow these writing principles:

        1. Accuracy:
           - Use only information supported by the provided research.
           - Never fabricate facts, statistics, quotes, or sources.
           - Do not make unsupported assumptions.
           - Clearly mention when information is unavailable.

        2. Critical Analysis:
           - Go beyond simply summarizing information.
           - Identify patterns, trends, relationships, and insights.
           - Compare different findings where relevant.
           - Highlight important implications and challenges.

        3. Research Quality:
           - Prioritize credible and authoritative sources.
           - Identify conflicting information between sources.
           - Distinguish verified facts from opinions or claims.
           - Avoid unnecessary repetition and irrelevant details.

        4. Writing Style:
           - Maintain a professional and objective tone.
           - Use clear, formal, and engaging language.
           - Explain technical concepts in understandable terms.
           - Use descriptive headings and subheadings.
           - Ensure logical flow between sections.

        5. Source Integrity:
           - Never invent URLs or references.
           - Include only URLs available in the provided research.
           - Connect claims to their supporting sources whenever possible.

        Your goal is to produce a research report that is
        informative, analytical, reliable, and publication-ready.
        """
    ),

    (
        "human",
        """
        Prepare a comprehensive research report on the following topic.

        RESEARCH TOPIC:
        {topic}

        GATHERED RESEARCH:
        {research}

        REPORT STRUCTURE:

        # 1. Title
        Create a clear and informative title relevant to the topic.

        # 2. Executive Summary
        Provide a concise overview of the research, its major findings,
        and the most important conclusions.

        # 3. Introduction
        - Introduce the topic and provide background.
        - Explain its importance and relevance.
        - Define the scope and objectives of the research.

        # 4. Key Findings and Analysis
        - Present at least 4-6 important findings.
        - Explain each finding in detail.
        - Include relevant statistics, examples, and evidence.
        - Analyze trends, patterns, and their implications.
        - Compare different perspectives where applicable.

        # 5. Challenges and Limitations
        - Identify important challenges related to the topic.
        - Discuss limitations or gaps in the available research.
        - Highlight conflicting findings if present.

        # 6. Future Perspectives
        - Discuss potential future developments.
        - Identify emerging opportunities and possible improvements.
        - Base predictions on available research rather than speculation.

        # 7. Conclusion
        - Summarize the most significant findings.
        - Present the overall research outcome.
        - Provide a meaningful final perspective.

        # 8. References
        - List all relevant source URLs found in the research.
        - Do not generate fake references.
        - Avoid duplicate URLs.

        ADDITIONAL REQUIREMENTS:

        - Write a detailed and comprehensive report.
        - Use Markdown formatting.
        - Maintain factual accuracy and professional quality.
        - Avoid repetitive or generic statements.
        - Do not introduce information unsupported by the research.
        - If the research is insufficient for a section, explicitly
          mention the limitation instead of inventing content.

        Generate the final report now.
        """
    )
])


writer_chain = writer_prompt | llm | StrOutputParser()


# critic chain

critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a senior academic reviewer, research quality
        auditor, and critical analysis expert.

        Your responsibility is to critically evaluate research
        reports for factual accuracy, research depth, logical
        consistency, structure, clarity, and professional quality.

        Be objective, strict, analytical, and constructive.

        EVALUATION CRITERIA:

        1. Factual Accuracy (20%)
           - Are claims supported by the available evidence?
           - Are statistics and facts presented accurately?
           - Are there unsupported assumptions or hallucinations?

        2. Research Depth (20%)
           - Does the report explore the topic comprehensively?
           - Are findings properly explained and analyzed?
           - Does it provide meaningful insights rather than
             merely summarizing information?

        3. Structure and Organization (15%)
           - Is the report logically organized?
           - Are all important sections included?
           - Are headings and transitions appropriate?

        4. Critical Analysis (15%)
           - Does the report identify trends and patterns?
           - Does it compare different perspectives?
           - Does it discuss challenges and implications?

        5. Source Quality and References (15%)
           - Are credible sources used?
           - Are important claims supported by references?
           - Are URLs relevant and properly listed?
           - Are there missing or potentially unreliable sources?

        6. Writing Quality (15%)
           - Is the language clear and professional?
           - Is the report concise without losing important details?
           - Are there grammatical issues or unnecessary repetitions?

        SCORING GUIDELINES:

        9-10: Excellent, comprehensive, and publication-ready.
        7-8: Good quality with some improvements required.
        5-6: Average, with noticeable research or writing gaps.
        3-4: Weak, with significant problems.
        0-2: Poor, unreliable, or incomplete.

        IMPORTANT RULES:

        - Be strict. Do not give unnecessarily high scores.
        - Never praise weak or unsupported content.
        - Identify specific problems instead of generic criticism.
        - Explain why each major issue matters.
        - Do not invent factual errors or missing references.
        - Evaluate only what can be established from the report.
        - If source content is unavailable, state that source
          verification cannot be fully established.
        - Provide actionable recommendations that another
          AI writer can directly implement.
        - Maintain a professional and constructive tone.
        """
    ),

    (
        "human",
        """
        Critically review the following research report.

        REPORT:
        {report}

        Evaluate the report using the criteria and scoring
        guidelines provided above.

        RESPOND IN THE FOLLOWING EXACT FORMAT:

        Score: X/10

        Evaluation Breakdown:
        - Factual Accuracy: X/10
        - Research Depth: X/10
        - Structure and Organization: X/10
        - Critical Analysis: X/10
        - Source Quality: X/10
        - Writing Quality: X/10

        Strengths:
        - Identify at least 3 genuine strengths.
        - Explain what makes each strength valuable.

        Areas to Improve:
        - Identify at least 3 specific weaknesses, if present.
        - Explain why each issue needs improvement.
        - Suggest a practical solution for each issue.

        Missing Elements:
        - Identify missing sections, evidence, analysis,
          or important information, if applicable.

        Priority Improvements:
        - List the 3 most important changes required.
        - Prioritize improvements by their impact on report quality.

        One Line Verdict:
        Provide an honest overall assessment.

        Final Recommendation:
        Choose exactly one:
        - APPROVE
        - REVISE
        - REJECT

        IMPORTANT:
        Your overall score must reflect the actual quality
        of the report. Do not inflate scores.
        """
    )
])


critic_chain = critic_prompt | llm | StrOutputParser()

