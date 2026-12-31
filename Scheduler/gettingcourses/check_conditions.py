from bisect import bisect_right
from bisect import bisect_left
from lib import ClassSession

class ConditionChecker:
    def __init__(self, payload: dict):
        self.personal_times = payload["preferences"]["personal times"]
        self.pinned_sections_classes_terms = payload["courses"] \
                                              ["pinned sections classes terms"]
        self.pinned_campuses = payload["preferences"]["pinned campuses"]
        self.course_code = ""
        self.section_letter = ''
        fixed_classes = []

    # section conditions--------------------------------------------------------

    def is_unusual_term(self, term: str) -> bool:
        unusual_term = ("L" in term) or (term == "FS") or (term == "WS")
        return unusual_term


    def is_lab_99(self, session_name: str) -> bool: # no one likes lab 99. Im sorry
        is_lab_99 = (("99") in session_name)
        return is_lab_99

    
    def __has_pinned_section_or_term(self) -> bool:
        return (
            self.pinned_sections_classes_terms != {} 
            and self.pinned_sections_classes_terms.get(self.course_code) != None
        )
                

    def isnt_fixed_section(self) -> bool:
        return (
            self.__has_pinned_section_or_term() and \
            self.pinned_sections_classes_terms[self.course_code] \
                                        .get("sections classes", {}) != {} and \
            self.section_letter not in self.pinned_sections_classes_terms
                                       [self.course_code]["sections classes"]
        )
    
    
    def has_no_classes(self, section_classes: list = []) -> bool:
        has_section_classes = (len(section_classes) == 0)
        return has_section_classes
    

    def isnt_fixed_terms(self, term: str):
        return (
            self.__has_pinned_section_or_term() and \
            self.pinned_sections_classes_terms[self.course_code]["terms"] != [] and \
            term not in self.pinned_sections_classes_terms[self.course_code]["terms"]
        )
    
    # class conditions----------------------------------------------------------
    
    def __has_chosen_class(self) -> bool:
        if not self.__has_pinned_section_or_term(): return False

        return (
            self.__has_pinned_section_or_term() and \
            self.pinned_sections_classes_terms[self.course_code] \
                            .get("sections classes", {}) != {} and \
            self.pinned_sections_classes_terms[self.course_code] \
                            ["sections classes"].get(self.section_letter) != None and \
            self.pinned_sections_classes_terms[self.course_code] \
                           ["sections classes"][self.section_letter] != []
        )
    

    def isnt_chosen_class(self, class_name: str) -> bool:
        return (
            self.__has_chosen_class() and class_name not in \
            self.pinned_sections_classes_terms[self.course_code]["sections classes"] \
                                              [self.section_letter]
        )


    def no_sessions_start(self, global_start_times: list = []) -> bool: # ran into empty case
        never_start = (global_start_times == [])
        return never_start


    def session_doesnt_start(self, time: str) -> bool:
        return time == ""

    # session conditions--------------------------------------------------------

    def outside_personal_times(self, curr_class: ClassSession) -> bool:
        for i in range(len(curr_class.start_times)):
            start_time = curr_class.start_times[i]

            curr_weekday_number = str(start_time[1] + start_time[2]*5)
            if curr_weekday_number not in self.personal_times: continue

            curr_day_personal_times = self.personal_times[curr_weekday_number]
            session_start_time = start_time[0]
            session_end_time = start_time[0] + curr_class.duration[i]

            for busy_start, busy_end in curr_day_personal_times:
                if session_start_time < busy_end and busy_start < session_end_time:
                    return True

        return False


    '''
    Used to identify, after processing all sessions, that if sessions were invalid
    and the current class/module is mandatory for that section, 
    the section is pruned 
    '''
    def is_fixed_class(self, curr_class_type: str) -> bool:
        return curr_class_type in self.fixed_classes
    
    
    def isnt_chosen_campus(self, campus: str) -> bool:
        return campus != [] and campus not in self.pinned_campuses
