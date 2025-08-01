from typing import Dict

from agents import Proxy, ScoreAgent, FetchDataAgent, ResultAgent, ReviewAnalysisAgent

class ReviewChain:
    def __init__(self, llm_config: Dict):
        super(__class__).__init__()

        self.__llm_config = llm_config
        self.__proxy = Proxy(llm_config, True)

        self._setup()

    def _setup(self):
        self._fetch_data_agent = FetchDataAgent(self.__llm_config, self.__proxy)
        self._review_analysis_agent = ReviewAnalysisAgent(self.__llm_config)
        self._score_agent = ScoreAgent(self.__llm_config, self.__proxy)
        self._result_agent = ResultAgent(self.__llm_config)

    def run(self, question: str) -> str:
        response = self._fetch_data_agent.call(question)
        response = self._review_analysis_agent.call(data=response)
        response = self._score_agent.call(response)
        return self._result_agent.call(data=response, question=question)